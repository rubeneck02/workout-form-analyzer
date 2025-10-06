import cv2
import mediapipe as mp
import numpy as np
import time 

# ----------------------------
# VIDEO PATH CONFIGURATION
# ----------------------------
# Change these paths to your test video files
INPUT_VIDEO_PATH = "./videos/standard-method/center-2clean-1barelynot.mp4"
OUTPUT_VIDEO_PATH = "./videos/exported-video.mp4"

# ----------------------------
# Constants
# ----------------------------

# Kipping detection
KIPPING_THRESHOLD = 0.30

# Rep detection thresholds
ELBOW_EXTENDED_THRESHOLD = 120  # Minimum elbow angle when fully extended (down position)
ELBOW_FLEXED_THRESHOLD = 100    # Minimum elbow angle when significantly flexed (up position)

# Scoring parameters
BOTTOM_IDEAL_ANGLE = 170.0      # Ideal elbow angle at bottom (fully extended)
BOTTOM_TOLERANCE = 25.0         # Tolerance for bottom position scoring
ASYMMETRY_PERFECT_THRESHOLD = 15.0  # Perfect asymmetry threshold
ASYMMETRY_TOLERANCE = 25.0      # Maximum asymmetry tolerance

# MediaPipe confidence thresholds
DETECTION_CONFIDENCE = 0.5
TRACKING_CONFIDENCE = 0.5

# Display settings
FONT_SCALE = 0.7
FONT_THICKNESS = 2
TEXT_COLOR = (0, 200, 255)
GREEN_COLOR = (0, 255, 0)
RED_COLOR = (0, 0, 255)
BLUE_COLOR = (100, 200, 255)

# ----------------------------
# Utility Functions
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

def score_from_deviation(value, ideal, tolerance, direction='low'):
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

def score_asymmetry(deviation, perfect_threshold=ASYMMETRY_PERFECT_THRESHOLD, tolerance=ASYMMETRY_TOLERANCE):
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
        return score, f"⚠️ Some leg kipping (knee swing ratio {kipping_ratio:.2f})"

def grade_score_with_reason(max_angle, top_reached, max_asymmetry, kipping_ratio,
                            bottom_ideal=BOTTOM_IDEAL_ANGLE, bottom_tol=BOTTOM_TOLERANCE):
    """
    Grade the pull-up rep and return score, reason, and breakdown.
    
    Args:
        max_angle: Maximum elbow angle during rep (bottom position)
        top_reached: Whether the mouth went above the hand
        max_asymmetry: Maximum asymmetry observed during top phase
        kipping_ratio: Ratio of hip-knee distance variation
        bottom_ideal: Ideal elbow angle at bottom
        bottom_tol: Tolerance for bottom position
    """
    # Score bottom position (elbow extension)
    bottom_score, bottom_reason = score_from_deviation(max_angle, bottom_ideal, bottom_tol, direction='high')
    
    # Score asymmetry during top phase
    asym_score, asym_reason = score_asymmetry(max_asymmetry)
    
    # Score kipping
    kipping_score, kipping_reason = score_kipping_hip_knee(kipping_ratio)

    # Score top position (whether mouth went above hand)
    if top_reached:
        top_score = 1.0
        top_reason = "✅ Top reached (mouth above hand)"
    else:
        top_score = 0.0
        top_reason = "❌ Top not reached (mouth below hand)"

    # Calculate final score (top and bottom weighted more heavily)
    final_score = round((((top_score * 2) + (bottom_score * 2) + asym_score + kipping_score) / 6) * 10, 1)

    # Create breakdown for individual component scores
    breakdown = {
        "top_score": round(top_score * 10 / 3, 2),
        "bottom_score": round(bottom_score * 10 / 3, 2),
        "asymmetry_score": round(asym_score * 10 / 6, 2),
        "kipping_score": round(kipping_score * 10 / 6, 2)
    }

    # Build reason string
    reason = [top_reason]

    if bottom_score == 1.0:
        reason.append("✅ Full extension")
    elif bottom_score == 0.0:
        reason.append(f"❌ Not enough extension (max angle {max_angle:.1f}°)")
    else:
        reason.append(f"⚠️ Bottom ROM {bottom_reason} (max angle {max_angle:.1f}°)")

    if asym_score == 1.0:
        reason.append("✅ Arms symmetrical at top")
    elif asym_score == 0.0:
        reason.append(f"❌ Poor symmetry at top ({asym_reason})")
    else:
        reason.append(f"⚠️ Elbow {asym_reason} at top")

    reason.append(kipping_reason)

    return final_score, " | ".join(reason), breakdown


# ---------- Mediapipe Setup ----------

mp_drawing = mp.solutions.drawing_utils
mp_pose = mp.solutions.pose

cap = cv2.VideoCapture(INPUT_VIDEO_PATH)

fps = cap.get(cv2.CAP_PROP_FPS)
frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))


# rotate width and height if needed
# VideoWriter
out = cv2.VideoWriter(
    OUTPUT_VIDEO_PATH,
    cv2.VideoWriter_fourcc(*'mp4v'),
    fps,
    (frame_width, frame_height)
)

# ----------------------------
# Rep Detection State Variables
# ----------------------------

rep_count = 0
state = "waiting_for_up"    # States: waiting_for_up, going_up, going_down
current_min = 180           # Minimum elbow angle during current rep
current_max = 0             # Maximum elbow angle during current rep
rep_data = []               # Store data for each completed rep
top_reached = False         # Whether mouth went above hand during current rep
current_max_asymmetry = 0.0 # Maximum asymmetry during top phase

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

        # rotate frame if needed
        # frame = cv2.rotate(frame, cv2.ROTATE_90_CLOCKWISE)

        # Process frame with MediaPipe
        image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image.flags.writeable = False
        results = pose.process(image)
        image.flags.writeable = True
        image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        h, w, _ = image.shape

        try:
            lm = results.pose_landmarks.landmark

            # Extract arm landmarks
            r_shoulder = [lm[mp_pose.PoseLandmark.RIGHT_SHOULDER.value].x,
                          lm[mp_pose.PoseLandmark.RIGHT_SHOULDER.value].y]
            r_elbow = [lm[mp_pose.PoseLandmark.RIGHT_ELBOW.value].x,
                       lm[mp_pose.PoseLandmark.RIGHT_ELBOW.value].y]
            r_wrist = [lm[mp_pose.PoseLandmark.RIGHT_WRIST.value].x,
                       lm[mp_pose.PoseLandmark.RIGHT_WRIST.value].y]

            l_shoulder = [lm[mp_pose.PoseLandmark.LEFT_SHOULDER.value].x,
                          lm[mp_pose.PoseLandmark.LEFT_SHOULDER.value].y]
            l_elbow = [lm[mp_pose.PoseLandmark.LEFT_ELBOW.value].x,
                       lm[mp_pose.PoseLandmark.LEFT_ELBOW.value].y]
            l_wrist = [lm[mp_pose.PoseLandmark.LEFT_WRIST.value].x,
                       lm[mp_pose.PoseLandmark.LEFT_WRIST.value].y]

            # Extract mouth and hand positions for top detection
            mouth_left_y = lm[9].y
            mouth_right_y = lm[10].y
            mouth_y = (mouth_left_y + mouth_right_y) / 2
            left_index_y = lm[mp_pose.PoseLandmark.LEFT_INDEX.value].y

            # Extract hip and knee positions for kipping detection
            l_hip = [lm[mp_pose.PoseLandmark.LEFT_HIP.value].x,
                     lm[mp_pose.PoseLandmark.LEFT_HIP.value].y]
            r_hip = [lm[mp_pose.PoseLandmark.RIGHT_HIP.value].x,
                     lm[mp_pose.PoseLandmark.RIGHT_HIP.value].y]
            l_knee = [lm[mp_pose.PoseLandmark.LEFT_KNEE.value].x,
                      lm[mp_pose.PoseLandmark.LEFT_KNEE.value].y]
            r_knee = [lm[mp_pose.PoseLandmark.RIGHT_KNEE.value].x,
                      lm[mp_pose.PoseLandmark.RIGHT_KNEE.value].y]

            # Calculate hip-knee distance for kipping detection
            hip_y = (l_hip[1] + r_hip[1]) / 2
            knee_y = (l_knee[1] + r_knee[1]) / 2
            hip_knee_dist = abs(knee_y - hip_y)

            # Calculate elbow angles
            r_angle = calculate_angle(r_shoulder, r_elbow, r_wrist)
            l_angle = calculate_angle(l_shoulder, l_elbow, l_wrist)
            asymmetry = abs(r_angle - l_angle)

            # ----------------------------
            # Rep Detection State Machine
            # ----------------------------

            if state == "waiting_for_up":
                # Wait for person to start moving down (elbows extending)
                if max(r_angle, l_angle) > ELBOW_EXTENDED_THRESHOLD:
                    state = "going_up"  # Person is moving down (elbows extending)
                    current_min = min(r_angle, l_angle)
                    current_max = max(r_angle, l_angle)
                    current_max_asymmetry = 0.0
                    max_hip_knee_dist = hip_knee_dist
                    min_hip_knee_dist = hip_knee_dist
                    top_reached = False

            elif state == "going_up":
                # Person is moving down (elbows extending)
                current_min = min(current_min, r_angle, l_angle)
                current_max = max(current_max, r_angle, l_angle)
                max_hip_knee_dist = max(max_hip_knee_dist, hip_knee_dist)
                min_hip_knee_dist = min(min_hip_knee_dist, hip_knee_dist)

                # Check if mouth goes above hand (top position reached)
                if mouth_y < left_index_y:
                    top_reached = True
                    state = "going_down"  # Person is now moving up (elbows flexing)
                    current_max_asymmetry = max(current_max_asymmetry, asymmetry)

                # Check if rep is complete (elbows extended again)
                elif max(r_angle, l_angle) > ELBOW_EXTENDED_THRESHOLD and current_min < ELBOW_FLEXED_THRESHOLD:
                    # Complete the rep
                    kipping_ratio = (max_hip_knee_dist - min_hip_knee_dist) / max_hip_knee_dist
                    rep_count += 1
                    score, reason, breakdown = grade_score_with_reason(
                        current_max, top_reached,
                        current_max_asymmetry, kipping_ratio
                    )
                    rep_data.append({
                        'rep': rep_count,
                        'min_angle': round(current_min, 1),
                        'max_angle': round(current_max, 1),
                        'max_asymmetry': round(current_max_asymmetry, 1),
                        'kipping_ratio': round(kipping_ratio, 2),
                        'score': score,
                        'reason': reason,
                        'breakdown': breakdown
                    })
                    state = "waiting_for_up"

            elif state == "going_down":
                # Person is moving up (elbows flexing)
                current_min = min(current_min, r_angle, l_angle)
                current_max = max(current_max, r_angle, l_angle)
                max_hip_knee_dist = max(max_hip_knee_dist, hip_knee_dist)
                min_hip_knee_dist = min(min_hip_knee_dist, hip_knee_dist)

                # Track asymmetry while mouth is above hand (top phase)
                if mouth_y < left_index_y:
                    current_max_asymmetry = max(current_max_asymmetry, asymmetry)

                # Check if rep is complete (elbows extended again)
                if max(r_angle, l_angle) > ELBOW_EXTENDED_THRESHOLD:
                    # Complete the rep
                    kipping_ratio = (max_hip_knee_dist - min_hip_knee_dist) / max_hip_knee_dist
                    rep_count += 1
                    score, reason, breakdown = grade_score_with_reason(
                        current_max, top_reached,
                        current_max_asymmetry, kipping_ratio
                    )
                    rep_data.append({
                        'rep': rep_count,
                        'min_angle': round(current_min, 1),
                        'max_angle': round(current_max, 1),
                        'max_asymmetry': round(current_max_asymmetry, 1),
                        'kipping_ratio': round(kipping_ratio, 2),
                        'score': score,
                        'reason': reason,
                        'breakdown': breakdown
                    })
                    state = "waiting_for_up"

            # ----------------------------
            # Display Information
            # ----------------------------

            # Display elbow angles on screen
            for angle, elbow in zip([r_angle, l_angle], [r_elbow, l_elbow]):
                px, py = int(elbow[0] * w), int(elbow[1] * h)
                cv2.putText(image, f"{int(angle)}°", (px + 10, py - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, FONT_SCALE, TEXT_COLOR, FONT_THICKNESS)
            
            # Display rep count
            cv2.putText(image, f"Reps: {rep_count}", (20, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, FONT_SCALE, GREEN_COLOR, FONT_THICKNESS)
            
            # Display current asymmetry
            cv2.putText(image, f"Asym: {current_max_asymmetry:.1f}°", (20, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, BLUE_COLOR, FONT_THICKNESS)
            
            # Display kipping status
            if max_hip_knee_dist > 0:
                current_kipping_ratio = (max_hip_knee_dist - min_hip_knee_dist) / max_hip_knee_dist
            else:
                current_kipping_ratio = 0.0

            if current_kipping_ratio > KIPPING_THRESHOLD:
                cv2.putText(image, f"Kipping", (20, 80),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, RED_COLOR, FONT_THICKNESS)
            else:
                cv2.putText(image, f"No kipping", (20, 80),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, TEXT_COLOR, FONT_THICKNESS)

        except Exception:
            pass

        # Draw pose landmarks
        mp_drawing.draw_landmarks(image, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)

        out.write(image)  # Save the frame

        frame_num += 1
        if frame_num % 100 == 0:
            print(f"Processed {frame_num} frames...")


cap.release()
out.release()

end = time.time()

# Print summary of all reps
print("\nSummary of Pull-Up Reps:")
for r in rep_data:
    print(f"Rep {r['rep']:>2}: Score: {r['score']}/10 | Min: {r['min_angle']}°, Max: {r['max_angle']}°, Max Asymmetry: {r['max_asymmetry']}°, Kipping Ratio: {r['kipping_ratio']:.2f}")
    print(f"  ↳ Reason: {r['reason']}")
    print(f"  ↳ Breakdown: Top: {r['breakdown']['top_score']:.2f}, Bottom ROM: {r['breakdown']['bottom_score']:.2f}, Asymmetry: {r['breakdown']['asymmetry_score']:.2f}, Kipping: {r['breakdown']['kipping_score']:.2f}")

if rep_data:
    print(f"Overall Average Score: {round(sum(r['score'] for r in rep_data)/len(rep_data), 1)}/10")
else:
    print("No valid reps detected.")

print(f"Total processing time: {end - start:.2f} seconds")

