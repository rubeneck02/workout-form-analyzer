## Introduction

This project aims to build a reliable **form analysis system** for strength exercises, using user-uploaded videos. For this prototype, the focus will be on **pull-ups**, as they present clear, well-defined movement phases and common faults.

---

##  Definition of Success

A successful outcome for this research and prototype will be a functional video analysis system that can:

* **Reliably detect and track key body landmarks** throughout the entire pull-up motion under typical user conditions (e.g., different camera angles, varying lighting).
* **Accurately track each attempted repetition**, ensuring that every pull-up is counted.
* **Consistently detect critical form faults**, including:

  * Not reaching the top position,
  * Insufficient range of motion,
  * Asymmetry,
  * Excessive kipping or leg swing.
* **Apply a clear numeric scoring system** (0.0–10.0) for each repetition, with transparent deductions based on fault severity, generating actionable, understandable feedback for the user.
* **Process videos in real-time or near real-time**, ensuring the tool is practical for everyday training.

---

## Prototype Design & Approach

To meet these success criteria, the system must detect body landmarks accurately and classify form faults with measurable thresholds. This relies on a robust **pose estimation framework**. Several alternative approaches were evaluated to determine the best fit for this prototype:

| Alternative     | Rating | What                                                                                                          |
| --------------- | ------ | ------------------------------------------------------------------------------------------------------------- |
| **MediaPipe**   | +++    | High accuracy for common single-person exercises; with lower compute requirements.                                   |
|                 | +++    | Very easy to set up; excellent documentation and examples.                                                    |
|                 | ++     | Handles typical poses well; may struggle with rare or highly dynamic movements.                               |
|                 | +++    | **Flutter-compatible:** Official (flutter_mediapipe) and community plugins available; proven mobile integration. |
| **YOLOv7**      | +++    | High detection accuracy, robust keypoint tracking, flexible for complex/multi-person scenes.                  |
|                 | ++     | Good community support and ongoing research improvements.                                                     |
|                 | ++     | Handles occlusion and fast motion better than simpler models.                                                 |
|                 | +++     | **Flutter-compatible:** Official (ultralytics_yolo) and community plugins exist enabling mobile deployment.            |
|                 | --     | Higher compute needed for real-time; setup more complex than MediaPipe.                                       |
| **Torchvision** | +++    | Custom models can be extremely accurate when well-trained.                                                    |
|                 | +++    | Maximum flexibility to handle rare poses or edge cases.                                                       |
|                 | ---    | Requires significant dev time, large labeled datasets, and compute resources.                                 |
|                 | ---    | **No Flutter support:** Typically runs server-side or in Python; mobile requires custom bridging.           |
| **OpenPose**    | +++    | Proven research-grade accuracy for full-body and multi-person pose estimation.                                |
|                 | ++     | Good at unusual or dynamic poses.                                                                             |
|                 | --     | Heavy compute needs; not optimized for mobile CPUs.                                                           |
|                 | --     | **No Flutter support:** No official or community plugin; needs custom native bridging or server API setup.  |

Choice: MediaPipe

Motivation:
- Efficient & Lightweight: BlazePose is optimized for real-time mobile use, requiring less compute power than alternatives.
- Flutter Support: Official and community Dart packages (flutter_mediapipe) enable smooth Flutter integration.
- Easy Setup: Well-documented with examples, allowing quick implementation and faster development.


Resources:
* [Comparison of MediaPipe, YOLOv7, Torchvision, and OpenPose](https://www.youtube.com/watch?v=uedp3CnXWmM)
* [In-depth comparison between MediaPipe and YOLOv7](https://www.youtube.com/watch?v=hCJIU0pOl5g)
* [flutter_mediapipe](https://pub.dev/packages/flutter_mediapipe)
* [ultralytics_yolo](https://pub.dev/packages/ultralytics_yolo)

---

## Validation & Testing Approach

To ensure the system meets its goals, thorough validation and testing will be conducted across a diverse set of scenarios:

* A **test video library** will be created, covering realistic pull-up performances:

  * **Perfect form pull-ups** (baseline).
  * Common faults, such as:

    * Chin not reaching above the bar,
    * Incomplete arm extension,
    * Asymmetrical pulling,
    * Mild to severe kipping or leg swing.
  * Tests will include varied angles conditions to simulate real-world use.
* The system’s outputs, landmark tracking, repetition counting, fault detection, numeric scores, and feedback, will be manually reviewed and compared to my own ground truth assessments to confirm accuracy.
* Grading consistency will be verified by checking whether the same faults lead to similar deductions across different videos and users.
* Success criteria will include achieving a **high agreement rate with human scorers** (e.g., >80% agreement on rep counting and major fault detection).

This ensures the prototype is not only technically accurate but also **practically useful**, robust, and consistent across realistic user scenarios.

---

## Prototyping

This section outlines how I’m designing the prototype to detect proper pull-up form and common mistakes. It’s structured to balance accuracy, practical recording, and real-world usability.


### Core Requirements

Before any detection happens, the input videos must meet a few basic but crucial standards. These **Core Requirements** ensure that the system has the best chance of analyzing the movement correctly:

* **Single Participant:** The video must contain only one person. This avoids confusion for the pose detection model and prevents accidental tracking of background figures.

* **Full Body Visibility:** The participant’s entire body must stay inside the camera frame for the entire movement. If not the model can lose track or jitter, causing inaccurate angles, glitchy overlays, or even missed repetitions.

* **High Contrast:** Participants should wear clothes that clearly stand out from the background. This improves landmark detection accuracy by helping the model distinguish limbs from the surroundings.

* **Consistent Start & End:** Each video should start and finish with the person in the same pose, hanging still. This consistency gives the system a clear baseline and ensures all repetitions are counted from the correct position.


### Detection Logic: How Good Form Is Verified

I’m prototyping with several methods to detect whether a pull-up is performed with proper form, focusing on key positions during the movement:

#### Bottom of the Movement; Full Extension

At the lowest point of a pull-up, the arms should be nearly fully extended. To detect this:

* **Elbow Angle Check:**

  * **How:** Measure whether the elbow reaches around 175 or x(depending on reference video) degrees, almost straight but not locked out.
  * **Why:** Prevents “half-reps” and ensures a full range of motion.

#### Top of the Movement (Peak Contraction)

At the highest point, I’m using two approaches:

* **Option 1: Elbow Angle Check**
  * **How:** Compare the elbow’s minimum angle to a reference angle.
  * **Why:** It's great for checking specific joint movement and lets you customize the desired range of motion. Plus, it's fairly forgiving if the camera angle isn't perfect. However, you'll need a good reference point to determine what a "correct" elbow angle should be.

* **Option 2: Mouth-to-Hand Y-axis Check**
  * **How:** Confirm that the mouth’s Y-coordinate is higher than the hands.
  * **Why:** This aligns with the classic standard, chin over bar, and works even without a reference video but stricter filming requirements.

#### Asymmetry Detection

Good pull-ups should look balanced on both sides. To catch asymmetrical pulling:

* **Option 1: Elbow Angle Difference (Throughout)**
  * **How:** Measure the difference between left and right elbow angles during the entire movement.
  * **Why:** Highlights uneven pulling strength or poor form.

* **Option 2: Elbow Angle Difference at Peak**
  * **How:** Check the elbow difference specifically at the top.
  * **Why:** Asymmetry is often most obvious when the pull-up is hardest.

#### Kipping (Leg Swinging) Detection

Proper pull-ups minimize leg swing:

* **Method: Knee-to-Hip Y-axis Convergence**

  * **How:** Look for moments when the knees move closer to the hips vertically, a sign of generating upward force with the legs.
  * **Why:** Identifies “cheat” reps that rely on momentum rather than pure pulling strength.

---

### Prototypes

To test different detection strategies, I’m developing two prototypes: one that works without a reference video and one that uses a reference for greater flexibility.

**Prototype 1:**

* **No reference video required**
* **Stricter recording requirements:**

  * Camera must be positioned at approximately bar height.
  * Filming must be done from the center for maximum accuracy.

[source code Prototype 1](/prototype/proto-no-ref.py)
(requires python3.10)

**Prototype 2:**

* **Reference video required**
* **More flexible recording:**

  * Allows for greater variation in camera angles and positioning.
  * Better suited for users with space or mobility limitations.
* **Custom range of motion:** lets users set a personalized range of motion based on the reference video provided.

[source code Prototype 2](/prototype/proto-ref.py)
(requires python3.10)


---

| Feature          | Prototype 1 (No Reference Video)    | Prototype 2 (With Reference Video)                    |
| ---------------- | ----------------------------------- | ----------------------------------------------------- |
| Bottom Extension | Elbow angle method                  | Elbow angle method                                    |
| Peak Contraction | Mouth-to-hand Y-axis check          | Elbow angle method (compared to reference)            |
| Asymmetry        | Elbow angle difference when chin is above bar | Elbow angle difference at peak, compared to reference |
| Kipping          | Knee-to-hip Y-axis convergence      | Knee-to-hip Y-axis convergence                        |

---

## Grading System
The maximum score for a rep is 10.0 points, which assumes perfect form. Deductions are applied based on specific technical faults that reduce the quality of the movement. The deduction weights reflect both the severity of the mistake and its impact on form, control, and range of motion.

| Criteria                       | Deduction    | Notes                                                                |
| ------------------------------ | ------------ | -------------------------------------------------------------------- |
| 🔻 **Chin not above bar**      | –3.3 pts     | Major deduction: Full range at the top not reached (incomplete rep). |
| 🔻 **Arms not fully extended** | –3.3? pts    | Heavy deduction: Missing full bottom range; may vary with amount.     |
| 🔻 **Leg kipping**             | –1.67? pts   | Moderate deduction: Indicates lack of control/cheating; varies by intensity.  |
| 🔻 **Left/right asymmetry**    | –1.67? pts   | Moderate deduction: elbow angle imbalance. varies by intensity.  |
| ✅ **Perfect rep**              | No deduction | Full ROM, symmetry, and control; earns full 10.0 points.             |


## Testing Prototypes
To evaluate how well each prototype detects good pull-up form and common mistakes, I created test videos that intentionally include different faults. This helped measure each prototype’s ability to identify errors like incomplete range of motion, asymmetry, and kipping, under various filming conditions.

#### Prototype 1 tests

| Test Case                                    | Summary of Results                                                                                                                                                                                                                                                                                                                                 | User Comments/Observations                                                                                                                                                                                                                                                                                                                                        |
| :------------------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [2 Clean Reps and 1 Barely Reached Top](./prototype/videos/standard-method/center-2clean-1barelynot.mp4) | Rep 1 & 2: Score 10.0/10 (Clean). Rep 3: Score 6.7/10 (Top not reached - mouth below hand). Overall Average: 8.9/10.                                                                                                                                                                                                                               | "Results are very accurate; chin was 1/2cm under the bar on the last rep, which it detected."                                                                                                                                                                                                                                                                    |
| [Clean Rep and 2 Don't Reach Bottom](./prototype/videos/standard-method/center-1clean-2nobottom.mp4) | Rep 1: Score 10.0/10 (Clean). Rep 2 & 3: Score 6.7/10 (Not enough extension). Overall Average: 7.8/10.                                                                                                                                                                                                                                              | "All accurate."                                                                                                                                                                                                                                                                                                                                                       |
| [1 Clean Rep and 2 Asymmetry](./prototype/videos/standard-method/center-1clean-2asym.mp4) | Rep 1: Score 10.0/10 (Clean). Rep 2: Score 8.3/10 (Poor symmetry at top). Rep 3: Score 8.3/10 (poor symmetry at top). Overall Average: 8.9/10.                                                                                                                                                                                     | "Aysmmetry detecteded accurately."                                                                                                                                          |
| [1 Clean Rep and 2 Kipping](./prototype/videos/standard-method/center-1clean-2kip.mp4) | Rep 1 & 2: Score 10.0/10 (Clean). Rep 3: Score 9.1/10 (Some kipping). Overall Average: 9.7/10.                                                                                                                                                                                                                                                    | "Rep 2 also contains some kipping, which it didn't fully detect."                                                                                                                                                                                                                                                                                                 |
| [Bad Camera Angle: 1 Clean, 1 Top Not Reached, 1 Kipping](./prototype/videos/other/reference-method/1clean-1notop-1kip.mp4) | Rep 1: Score 8.4/10 (Elbow asymmetry off). Rep 2: Score 10.0/10 (Clean). Rep 3: Score 8.0/10 (Elbow asymmetry off, some kipping). Overall Average: 8.8/10. | "At worse camera angles like off-center and camera lower, it will become less accurate in measuring the top of the rep and asymmetry. Prototype 2 performed perfect on this one." |

---

#### Prototype 2 tests

| Test Case                                        | Summary of Results                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      | User Comments/Observations                                                                                                                                                                                                                                                                                                                                                                                             |
| :----------------------------------------------- | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [1 Clean, 1 Top Not Reached, 1 Kipping](./prototype/videos/reference-method/1clean-1notop-1kip.mp4)  [(Refernce video)](./prototype/videos/reference-method/reference.mp4)| Rep 1: Score 10.0/10 (Clean). Rep 2: Score  6.6/10 (Top not reached - both arms). Rep 3: Score 9/10 (Some kipping). Overall Average: 8.5/10.                                                                                                                                                                                                                                                                                                                                                                          | "Results all accurate."                                                                                                                                                                                                                                                                                                                                                                                                |
| [2 Clean, 2 Asymmetry](./prototype/videos/reference-method/2clean-2asym.mp4) [(Refernce video)](./prototype/videos/reference-method/reference.mp4) | Rep 1: Score 8.2/10/10 (Only left arm failed to reach top, some kipping). Rep 2: Score 10.0/10 (Clean). Rep 3: Score 6.6/10 (Only left arm failed to reach top, poor symmetry). Rep 4: Score 6.6/10 (Only right arm failed to reach top, poor symmetry). Overall Average: 7.8/10.                                                                                                                                                                                                                                       | "First rep not measured correctly; it did reach the top, also measured some kipping. Other reps are correct (because asymmetry one arm also doesn't reach the required angle, so it will also give minus points for that)."                                                                                                                                                                                        |
| [Excessive Camera Angle: 2 Clean, 1 Barely Not Reached Top](./prototype/videos/bad-angle/2clean-1barelynot.mp4) [(Refernce video)](./prototype/videos/bad-angle/reference.mp4) | Rep 1: Score 10.0/10 (Clean). Rep 2: Score 9.5/10 (bottom ROM misses extension). Rep 3: Score 7.2/10 (Only left arm failed to reach top, elbow asymmetry off). Overall Average: 8.9/10. | "At wider camera angles, it becomes harder to accurately detect elbow angles because the arms may be partially obstructed by the body. This can lead to incorrect detection of the top position and asymmetry. To ensure accuracy, both arms should remain fully visible in the frame." |

---

### Testing Summary
Prototype 1 delivers highly accurate results when the recommended filming guidelines are followed, specifically, placing the camera at bar height and centered. It did occasionally miss subtle kipping, but this may be due to the legs not being fully straight in the test videos. Accuracy decreases when the camera is off-center or positioned too low, especially for detecting asymmetry and the top position of the rep. Also changed the asymmetry detection to focus solely on the top of the repetition. This is because rapid movements during the rest of the rep can compromise pose accuracy. The slower, more controlled movement typically seen at the peak of the repetition ensures more reliable and precise asymmetry measurements.

Prototype 2 handles challenging camera angles and arm asymmetry detection better, but it still requires both arms to remain clearly visible in the frame to accurately calculate elbow angles. Overall, Prototype 2 is slightly less precise than Prototype 1 when measuring whether the top of the rep is fully reached.

If it’s feasible to follow the filming requirements, Prototype 1 is the better option for consistent, precise measurements. However, if you need more flexibility in camera placement or want to set custom range-of-motion standards (e.g., a different bottom angle or a head position below the bar), Prototype 2 offers good accuracy with those adjustments.

--- 

### **Processing Modes**
To support different devices and user needs, the system offers two types of video analysis:

**Real-Time Processing**

* **How it works:** Calculations and visual overlays are performed live on each frame.
* **Pros:**

  * Instant feedback: see results immediately.
* **Cons:**

  * Can run slower on devices with weaker CPUs.
  * Requires the user’s device to handle all processing.
  * Processed video is not stored.


**Export Processing**

* **How it works:** The video is analyzed frame-by-frame, overlays are added, and a final annotated video is exported.
* **Pros:**

  * Faster overall processing loop.
  * Heavy lifting can be done on a server instead of the user’s device.
* **Cons:**

  * You’ll need to wait for the final video to be generated.

[source code export variant Prototype 1](/prototype/proto-no-ref-export.py)
[source code export variant Prototype 2](/prototype/proto-ref-export.py)


---

### Time Complexity

**Main loop:**
For each frame:

* **Run MediaPipe Pose:** \~O(P) depends on input resolution (**P = number of pixels**) because inference cost grows with image size.
* **Calculate angles:** O(1) uses a fixed number of landmarks, so cost is constant.
* **State machine & score calculation:** O(1) checks and updates.
* **Draw and display overlays:** O(1) does not depend on image size in a meaningful way for small overlays.

**Per frame:** Mainly driven by pose inference → **O(P)**

**Overall:** For F frames → **Total Time Complexity = O(F × P)**


**Key takeaway:** Both the number of frames (F) and input resolution (P) affect total runtime.

**Testing:**

| Category | Device 1: CPU | Device 1: GPU | Device 2: CPU | Device 2: GPU |
|---|---|---|---|---|
| **CPU** | Ryzen 3700X | RTX 2070 | Intel® Core™ i5-3437U | Intel® HD Graphics 4000 |
| **GPU** | RTX 2070 | - | Intel® HD Graphics 4000 | - |
| **Prototype** | 1 | 1 | 1 | 1 |
| **Variant** | Live (client) | Export (server) | Live (client) | Export (server) |
| **20s 1080p 30fps Time (sec)** | 27.52 | 26.21 | 53.41 | 64.95 |
| **20s 1080p 30fps % Change (Live vs Export)** | -4.76% | - | 21.61% | - |
| **20s 1080p 60fps Time (sec)** | 55.99 | 51.26 | 118.49 | 125.89 |
| **20s 1080p 60fps % Change (Live vs Export)** | -8.45% | - | 6.25% | - |
| **20s 2160p 30fps Time (sec)** | 47.64 | 68.73 | 93.20 | 129.13 |
| **20s 2160p 30fps % Change (Live vs Export)** | 44.27% | - | 38.55% | - |
| **120s 1080p 30fps Time (sec)** | 166.85 | 158.18 | 341.60 | 384.29 |
| **120s 1080p 30fps % Change (Live vs Export)** | -5.20% | - | 12.49% | - |

**compressed to 720p**

| Category | Device 1: CPU | Device 1: GPU |
|---|---|---|
| **CPU** | Ryzen 3700X | RTX 2070 |
| **GPU** | RTX 2070 | - |
| **Prototype** | 1 | 1 |
| **Variant** | Live (client) | Export (server) |
| **20s 1080p 30fps Time (sec)** | *(Data not provided)* | *(Data not provided)* |
| **20s 1080p 30fps % Change (Live vs Export)** | - | - |
| **20s 1080p 60fps Time (sec)** | *(Data not provided)* | *(Data not provided)* |
| **20s 1080p 60fps % Change (Live vs Export)** | - | - |
| **20s 2160p 30fps Time (sec)** | 24.87 | 20.63 |
| **20s 2160p 30fps % Change (Live vs Export)** | -17.05% | - |
| **120s 1080p 30fps Time (sec)** | 149.38 | 126.00 |
| **120s 1080p 30fps % Change (Live vs Export)** | -15.65% | - |

to improve time/efficiency you can compress the video. this will have no(not found any while testing) impact on the pose accuracy

#### Space Complexity
**You store:**

Example for 15 s video:

Processed JSON output (angles, flags, annotations): ~0.5–6 KB.

Final annotated MP4: ~2–20 MB at 720p.

**Numerical insight:**

Space scales linearly with video length, quality and rep amount.

## Scalability
Because processing the video analysis can demand significant computing power, the system is designed to scale efficiently. For most users, video analysis runs directly on their own device. This provides instant feedback without any waiting time and keeps server costs minimal, since videos won’t be stored or processed remotely.

However, local processing does require a decent CPU. For those who want a smoother, more powerful experience, server-side processing will be offered as a premium feature. Premium users can choose to have videos analyzed frame-by-frame on dedicated servers, with all the heavy lifting done externally. In addition, videos will be securely stored, allowing you to rewatch the set with the overlay.

This approach keeps costs low and performance accessible for everyone, while offering extra convenience and value to those who opt for premium.

To broaden the system’s ability to analyze different exercises, there are two main approaches:

1. **Hardcode logic per exercise: ** You can expand support by manually coding the form-check logic for each exercise, starting with the most popular ones (e.g., squats, deadlifts, shoulder press). This ensures high accuracy and a tailored experience, but it’s time-consuming and less scalable in the long term.

2. **Custom form-check builder:** Alternatively, you can create a more flexible system where users define their own form checks. They could select specific joints to monitor (e.g., elbows, knees) and set their own target angles, thresholds, or symmetry rules. This allows users to tailor the analysis to any movement, but it requires some understanding of biomechanics and how the system interprets joint data.

Both approaches have trade-offs. Hardcoded logic offers precision and ease-of-use, while custom tools give power and flexibility to those who want more control.

---

## conclusion
These prototypes shows that it’s possible to automatically check pull-up form in a way that’s both accurate and easy to use. By using MediaPipe for body tracking and simple logic for spotting mistakes, the system gives helpful feedback on key things like range of motion, control, and asymmetry.

Tests showed the system works well, it can spot most common mistakes like not getting the chin over the bar, not fully extending the arms, swinging the legs too much, or pulling unevenly. The results were close to what a human would score, especially if the video is filmed from the right angle.

There are two versions of the system. The first one doesn’t need a reference video, but it works best when the camera is placed correctly (at bar height and centered). The second version lets users film from more flexible angles by comparing their movement to a reference video. Both versions give clear scores and feedback, but Prototype 1 tends to be a bit more consistent, as long as the filming setup is followed.

The system runs fast enough for real-time feedback on most modern devices. If a user has a slower phone or wants to watch videos back, there’s an option to process the video on a server instead. You can also compress videos to speed things up, without losing accuracy.

There are still limits: the system needs a clear view of the full body, and it might struggle with tricky angles. But overall, it works well in everyday situations.

In the future, this same approach could be used for other exercises like squats or push-ups. Or allow users to create their own custom form checks. With more testing and features, this tool could become a smart workout coach, helping people get better results, one rep at a time.


## Description of Help Received

* **Open Source Libraries and Tools:** Used MediaPipe pose docs that sped up development and gave me an insight of the pose landmarks.

* **YouTube Videos:** Watched helpful videos that explained key concepts clearly and showed practical examples, which made it easier to understand the tech and how to deploy it.

* **Feedback from Teacher:** Timothy helped clarify the definition of a successful prototype and guided me in presenting it more clearly. Luuk suggested using comparison tables for the prototypes and their time complexity
