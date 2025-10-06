import cv2
import mediapipe as mp
import numpy as np
import time

# ----------------------------
# VIDEO PATH CONFIGURATION
# ----------------------------
# Change these paths to your test video files
INPUT_VIDEO_PATH = "./videos/reference-method/1clean-1notop-1kip.mp4"
OUTPUT_VIDEO_PATH = "./videos/exported-video.mp4"
REFERENCE_VIDEO_PATH = "./videos/reference-method/reference.mp4"  # Optional: for extracting reference angles

# ----------------------------
# REFERENCE ANGLES (Hardcoded for Testing)
# ----------------------------
# NOTE: In a real-world application, these values would be automatically extracted
# from the reference video. They are hardcoded here for testing purposes only.
# These represent the ideal elbow angles at top and bottom positions from the reference video.

# ----------------------------
# Constants
# ----------------------------

# Kipping detection
KIPPING_THRESHOLD = 0.25

TOP_LEFT_IDEAL = 34.3 + 4
TOP_RIGHT_IDEAL = 49.3 + 4

BOTTOM_LEFT_IDEAL = 179.3
BOTTOM_RIGHT_IDEAL = 179.4

# Rep detection thresholds
ELBOW_EXTENDED_THRESHOLD = 120  # Minimum elbow angle when fully extended (down position)
ELBOW_FLEXED_THRESHOLD = 100    # Minimum elbow angle when significantly flexed (up position)


TOP_TOL=30.0
BOTTOM_TOL=25.0
ASYMMETRY_PERFECT_THRESHOLD = 15.0 
ASYMMETRY_TOL=30

# MediaPipe confidence thresholds
DETECTION_CONFIDENCE = 0.5
TRACKING_CONFIDENCE = 0.5

# ----------------------------
# Angle calculation
# ----------------------------

def calculate_angle(a, b, c):
    """
    Calculate the angle between three points (a, b, c) where b is the vertex.
    Returns angle in degrees.
    """
    a, b, c = np.array(a), np.array(b), np.array(c)
    radians = np.arctan2(c[1] - b[1], c[0] - b[0]) - np.arctan2(a[1] - b[1], a[0] - b[0])
    angle = np.abs(radians * 180.0 / np.pi)
    return 360 - angle if angle > 180 else angle

# ----------------------------
# Scoring helpers
# ----------------------------

def score_from_deviation(value, ideal, tolerance, direction):
    """
    Score based on deviation from ideal value.
    direction: 'low' means lower is better, 'high' means higher is better
    """
    deviation = (value - ideal) if direction == 'low' else (ideal - value)
    if deviation <= 0:
        return 1.0, "perfect"
    elif deviation >= tolerance:
        return 0.0, "too far"
    else:
        return 1.0 - (deviation / tolerance), f"off by {round(abs(deviation), 1)}°"

def score_asymmetry(deviation, perfect_threshold=ASYMMETRY_PERFECT_THRESHOLD, tolerance=ASYMMETRY_TOL):
    """
    Score asymmetry based on deviation between left and right arm angles.
    """
    if deviation <= perfect_threshold:
        return 1.0, "perfect"
    elif deviation >= tolerance:
        return 0.0, f"asymmetry {deviation:.1f}° exceeds {tolerance}°"
    else:
        score = 1.0 - ((deviation - perfect_threshold) / (tolerance - perfect_threshold))
        return score, f"asymmetry off by {deviation:.1f}°"

def score_kipping_hip_knee(kipping_ratio, threshold=KIPPING_THRESHOLD):
    """
    Score kipping based on hip-knee distance variation ratio.
    Lower ratio = less kipping = better score.
    """
    if kipping_ratio <= threshold:
        return 1.0, "✅ No kipping (knee swing minimal)"
    elif kipping_ratio >= threshold * 2:
        return 0.0, f"❌ Excessive kipping (knee swing ratio {kipping_ratio:.2f})"
    else:
        score = 1.0 - ((kipping_ratio - threshold) / threshold)
        return score, f"⚠️ Some kipping (knee swing ratio {kipping_ratio:.2f})"

def grade_score_with_reason(min_r, max_r, min_l, max_l,top_reached, kipping_ratio,):
    """
    Grade the pull-up rep and return score, reason, and breakdown.
    
    Args:
        min_r_angle: Minimum elbow angle during rep (top position) right
        max_r_angle: Maximum elbow angle during rep (bottom position) right
        min_l_angle: Minimum elbow angle during rep (top position) left
        max_l_angle: Maximum elbow angle during rep (bottom position) left
        top_reached: Whether the elbow angle reached reference angle
        max_asymmetry: Maximum asymmetry observed during top phase
        kipping_ratio: Ratio of hip-knee distance variation
        bottom_ideal: Ideal elbow angle at bottom
        bottom_tol: Tolerance for bottom position
    """
    # TOP
    top_score_l, _ = score_from_deviation(min_l, TOP_LEFT_IDEAL, TOP_TOL, direction='low')
    top_score_r, _ = score_from_deviation(min_r, TOP_RIGHT_IDEAL, TOP_TOL, direction='low')

    # BOTTOM (use max of both arms and max ideal)
    actual_max_bottom = max(max_l, max_r)
    ideal_max_bottom = min(max(BOTTOM_LEFT_IDEAL, BOTTOM_RIGHT_IDEAL), 170)
    bottom_score, bottom_reason = score_from_deviation(actual_max_bottom, ideal_max_bottom, BOTTOM_TOL, direction='high')

    # Asymmetry: diff of top flexion angles
    top_dev_r = min_r - TOP_RIGHT_IDEAL
    top_dev_l = min_l - TOP_LEFT_IDEAL
    top_asymmetry_value = abs(top_dev_r - top_dev_l)
    top_asymmetry_score, top_asymmetry_reason = score_asymmetry(top_asymmetry_value)

    # Kipping
    kipping_score, kipping_reason = score_kipping_hip_knee(kipping_ratio)

    if not top_reached:
        if min_r > TOP_RIGHT_IDEAL and min_l > TOP_LEFT_IDEAL:
            top_score_r = 0.0
            top_score_l = 0.0
            top_reason = "❌ Top not reached (both arms)"
        elif min_r > TOP_RIGHT_IDEAL:
            top_score_r = 0.0
            top_reason = "⚠️ Only right arm failed to reach top"
        elif min_l > TOP_LEFT_IDEAL:
            top_score_l = 0.0
            top_reason = "⚠️ Only left arm failed to reach top"
        else:
            top_reason = "✅ Top reached"
    else:
        top_reason = "✅ Top reached"


    # Final score same weights as no-ref
    # Top score is avg of left + right
    WEIGHT_TOP = 1.67
    WEIGHT_BOTTOM = 3.3
    WEIGHT_ASYM = 1.67
    WEIGHT_KIP = 1.67
    final_score = round(
        (top_score_r * WEIGHT_TOP +
        bottom_score * WEIGHT_BOTTOM +
        top_score_l * WEIGHT_TOP +
        top_asymmetry_score * WEIGHT_ASYM +
        kipping_score * WEIGHT_KIP), 1
    )
    breakdown = {
        "top_left": round(top_score_l * WEIGHT_TOP, 2),
        "top_right": round(top_score_r * WEIGHT_TOP, 2),
        "bottom": round(bottom_score * WEIGHT_BOTTOM, 2),
        "asymmetry": round(top_asymmetry_score * WEIGHT_ASYM, 2),
        "kipping": round(kipping_score * WEIGHT_KIP, 2)
    }

    reason = [top_reason]
    if bottom_score == 1.0:
        reason.append("✅ Full extension")
    elif bottom_score == 0.0:
        reason.append(f"❌ Not enough elbow extension ({bottom_reason})")
    else:
        reason.append(f"⚠️ Bottom ROM misses a little extension ({bottom_reason})")

    if top_asymmetry_score == 1.0:
        reason.append("✅ Arms symmetrical at top")
    elif top_asymmetry_score == 0.0:
        reason.append(f"❌ Poor symmetry at top ({top_asymmetry_reason})")
    else:
        reason.append(f"⚠️ Elbow {top_asymmetry_reason} at top")

    reason.append(kipping_reason)

    return final_score, " | ".join(reason), breakdown

# ----------------------------
# Mediapipe setup
# ----------------------------

mp_drawing = mp.solutions.drawing_utils
mp_pose = mp.solutions.pose

# Load the video to analyze
cap = cv2.VideoCapture(INPUT_VIDEO_PATH)
# Uncomment below to process the reference video instead:
# cap = cv2.VideoCapture(REFERENCE_VIDEO_PATH)

fps = cap.get(cv2.CAP_PROP_FPS)
frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))


# Rotate if needed:
# depending on video rotation
rotate = False  # set to False if not needed

# VideoWriter
out = cv2.VideoWriter(
    OUTPUT_VIDEO_PATH,
    cv2.VideoWriter_fourcc(*'mp4v'),
    fps,
    (frame_height, frame_width) if rotate else (frame_width, frame_height)
)

# ----------------------------
# Rep detection state
# ----------------------------

rep_count = 0
state = "waiting_for_up"    # States: waiting_for_up, going_up, going_down
current_min_r = 180         # Minimum right elbow angle during current rep
current_max_r = 0           # Maximum right elbow angle during current rep
current_min_l = 180         # Minimum left elbow angle during current rep
current_max_l = 0           # Maximum left elbow angle during current rep
rep_data = []               # Store data for each completed rep
top_reached = False

# Kipping detection variables
max_hip_knee_dist = 0.0     # Maximum hip-knee distance during rep
min_hip_knee_dist = 1.0     # Minimum hip-knee distance during rep

start = time.time()

with mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5) as pose:
    frame_num = 0
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        # Rotate if needed:
        # depending on video rotation
        if rotate:
            frame = cv2.rotate(frame, cv2.ROTATE_90_CLOCKWISE)

        image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image.flags.writeable = False
        results = pose.process(image)
        image.flags.writeable = True
        image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        h, w, _ = image.shape

        try:
            lm = results.pose_landmarks.landmark

            r_shoulder = [lm[mp_pose.PoseLandmark.RIGHT_SHOULDER.value].x, lm[mp_pose.PoseLandmark.RIGHT_SHOULDER.value].y]
            r_elbow = [lm[mp_pose.PoseLandmark.RIGHT_ELBOW.value].x, lm[mp_pose.PoseLandmark.RIGHT_ELBOW.value].y]
            r_wrist = [lm[mp_pose.PoseLandmark.RIGHT_WRIST.value].x, lm[mp_pose.PoseLandmark.RIGHT_WRIST.value].y]
            r_angle = calculate_angle(r_shoulder, r_elbow, r_wrist)

            l_shoulder = [lm[mp_pose.PoseLandmark.LEFT_SHOULDER.value].x, lm[mp_pose.PoseLandmark.LEFT_SHOULDER.value].y]
            l_elbow = [lm[mp_pose.PoseLandmark.LEFT_ELBOW.value].x, lm[mp_pose.PoseLandmark.LEFT_ELBOW.value].y]
            l_wrist = [lm[mp_pose.PoseLandmark.LEFT_WRIST.value].x, lm[mp_pose.PoseLandmark.LEFT_WRIST.value].y]
            l_angle = calculate_angle(l_shoulder, l_elbow, l_wrist)

            current_min_r = min(current_min_r, r_angle)
            current_max_r = max(current_max_r, r_angle)
            current_min_l = min(current_min_l, l_angle)
            current_max_l = max(current_max_l, l_angle)

            max_elbow_angle = max(r_angle, l_angle)
            min_elbow_angle = min(r_angle, l_angle)

            l_hip = [lm[mp_pose.PoseLandmark.LEFT_HIP.value].x, lm[mp_pose.PoseLandmark.LEFT_HIP.value].y]
            r_hip = [lm[mp_pose.PoseLandmark.RIGHT_HIP.value].x, lm[mp_pose.PoseLandmark.RIGHT_HIP.value].y]
            l_knee = [lm[mp_pose.PoseLandmark.LEFT_KNEE.value].x, lm[mp_pose.PoseLandmark.LEFT_KNEE.value].y]
            r_knee = [lm[mp_pose.PoseLandmark.RIGHT_KNEE.value].x, lm[mp_pose.PoseLandmark.RIGHT_KNEE.value].y]

            hip_y = (l_hip[1] + r_hip[1]) / 2
            knee_y = (l_knee[1] + r_knee[1]) / 2
            hip_knee_dist = abs(knee_y - hip_y)

            if state == "waiting_for_up":
                if max_elbow_angle > ELBOW_EXTENDED_THRESHOLD:
                    state = "going_up"
                    current_min_r = r_angle
                    current_max_r = r_angle
                    current_min_l = l_angle
                    current_max_l = l_angle
                    max_hip_knee_dist = hip_knee_dist
                    min_hip_knee_dist = hip_knee_dist
                    top_reached = False

            elif state == "going_up":
                current_min_r = min(current_min_r, r_angle)
                current_max_r = max(current_max_r, r_angle)
                current_min_l = min(current_min_l, l_angle)
                current_max_l = max(current_max_l, l_angle)

                max_hip_knee_dist = max(max_hip_knee_dist, hip_knee_dist)
                min_hip_knee_dist = min(min_hip_knee_dist, hip_knee_dist)

                if (current_min_r <= TOP_RIGHT_IDEAL) and (current_min_l <= TOP_LEFT_IDEAL):
                    top_reached = True
                    state = "going_down"
                elif max_elbow_angle > ELBOW_EXTENDED_THRESHOLD and current_min_r < ELBOW_FLEXED_THRESHOLD:
                    rep_count += 1
                    kipping_ratio = (max_hip_knee_dist - min_hip_knee_dist) / max_hip_knee_dist
                    score, reason, breakdown = grade_score_with_reason(
                        current_min_r, current_max_r, current_min_l, current_max_l, top_reached, kipping_ratio
                    )
                    rep_data.append({
                        'rep': rep_count,
                        'min_angle_r': round(current_min_r, 1),
                        'max_angle_r': round(current_max_r, 1),
                        'min_angle_l': round(current_min_l, 1),
                        'max_angle_l': round(current_max_l, 1),
                        'kipping_ratio': round(kipping_ratio, 2),
                        'score': score,
                        'reason': reason,
                        'breakdown': breakdown
                    })
                    current_min_r, current_max_r = 180, 0
                    current_min_l, current_max_l = 180, 0
                    top_reached = False
                    state = "waiting_for_up"

            elif state == "going_down":
                current_min_r = min(current_min_r, r_angle)
                current_max_r = max(current_max_r, r_angle)
                current_min_l = min(current_min_l, l_angle)
                current_max_l = max(current_max_l, l_angle)

                max_hip_knee_dist = max(max_hip_knee_dist, hip_knee_dist)
                min_hip_knee_dist = min(min_hip_knee_dist, hip_knee_dist)

                if max_elbow_angle > ELBOW_EXTENDED_THRESHOLD:
                    rep_count += 1
                    kipping_ratio = (max_hip_knee_dist - min_hip_knee_dist) / max_hip_knee_dist
                    score, reason, breakdown = grade_score_with_reason(
                        current_min_r, current_max_r, current_min_l, current_max_l, top_reached, kipping_ratio
                    )
                    rep_data.append({
                        'rep': rep_count,
                        'min_angle_r': round(current_min_r, 1),
                        'max_angle_r': round(current_max_r, 1),
                        'min_angle_l': round(current_min_l, 1),
                        'max_angle_l': round(current_max_l, 1),
                        'kipping_ratio': round(kipping_ratio, 2),
                        'score': score,
                        'reason': reason,
                        'breakdown': breakdown
                    })
                    current_min_r, current_max_r = 180, 0
                    current_min_l, current_max_l = 180, 0
                    state = "waiting_for_up"

            # --- OVERLAY DRAW ---
            # Elbow angles at the elbow
            for angle, elbow, ideal in zip([r_angle, l_angle], [r_elbow, l_elbow], [TOP_RIGHT_IDEAL, TOP_LEFT_IDEAL]):
                px, py = int(elbow[0] * w), int(elbow[1] * h)
                color = (0, 255, 0) if angle <= ideal else (0, 0, 255)
                cv2.putText(image, f"{int(angle)}°", (px + 10, py - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

            # Ideal target angles at top corner
            cv2.putText(image, f"Ideal Top L: {TOP_LEFT_IDEAL}°", (20, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
            cv2.putText(image, f"Ideal Top R: {TOP_RIGHT_IDEAL}°", (20, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)

            # Rep count and kipping
            kipping_ratio = (max_hip_knee_dist - min_hip_knee_dist) / max_hip_knee_dist if max_hip_knee_dist > 0 else 0
            cv2.putText(image, f"Reps: {rep_count}", (20, 80),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            # Calculate kipping ratio safely
            if max_hip_knee_dist > 0:
                current_kipping_ratio = (max_hip_knee_dist - min_hip_knee_dist) / max_hip_knee_dist
            else:
                current_kipping_ratio = 0.0

            # Choose color based on threshold
            if current_kipping_ratio > KIPPING_THRESHOLD:
                kipping_color = (0, 0, 255)  # Red for too much kipping
                # Draw the text
                cv2.putText(image, f"Kipping", (20, 105),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8,  (0, 0, 255), 2)
            else:
                cv2.putText(image, f"No kipping", (20, 105),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8,  (0, 200, 255), 2)

        except Exception:
            pass

        mp_drawing.draw_landmarks(image, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)

        out.write(image)  # Save the frame

        frame_num += 1
        if frame_num % 100 == 0:
            print(f"Processed {frame_num} frames...")

cap.release()
out.release()

end = time.time()

print("\nSummary of Pull-Up Reps:")
for r in rep_data:
    # ({r['min_angle_r']:.1f}°-{TOP_RIGHT_IDEAL}°) - ({r['min_angle_l']:.1f}°-{TOP_LEFT_IDEAL}°)
    asymmetry_l =  abs(round(TOP_LEFT_IDEAL - r['min_angle_l'], 1))
    asymmetry_r = abs(round(TOP_RIGHT_IDEAL - r['min_angle_r'], 1))

    print(f"Rep {r['rep']:>2}: Score: {r['score']}/10 | "
          f"Min: L {r['min_angle_l']}°, R {r['min_angle_r']}° | "
          f"Max: L {r['max_angle_l']}°, R {r['max_angle_r']}° | "
          f"Asymmetry: L {asymmetry_l}° R {asymmetry_r} | "
          f"Kipping Ratio: {r['kipping_ratio']:.2f}")
    print(f"  ↳ Reason: {r['reason']}")
    print(f"  ↳ Breakdown: Top Right: {r['breakdown']['top_right']:.2f}, "
          f"Top Left: {r['breakdown']['top_left']:.2f}, "
          f"Bottom: {r['breakdown']['bottom']:.2f}, "
          f"Asymmetry: {r['breakdown']['asymmetry']:.2f}, "
          f"Kipping: {r['breakdown']['kipping']:.2f}")

if rep_data:
    avg_score = round(sum(r['score'] for r in rep_data) / len(rep_data), 1)
    print(f"\nOverall Average Score: {avg_score}/10")
else:
    print("No valid reps detected.")

print(f"Total processing time: {end - start:.2f} seconds")
