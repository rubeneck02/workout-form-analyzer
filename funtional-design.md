## Functional Design

## Introduction & Problem Statement
Most gym logging apps today act like notebooks. You type in your sets, weights, and reps, and that’s it. There’s no sense of motivation, no intelligent feedback, and no real connection with your fitness community. Users are left lifting alone, with no way to know if they’re improving their form or how their progress stacks up against their friends.

This lack of feedback and social engagement often leads to plateaus, loss of motivation, and incorrect form that goes unnoticed

Idea Summary
The idea is to create a smart, social gym logging app that goes beyond basic tracking. It motivates users, provides intelligent feedback on form, and helps people stay connected with their fitness community.


### **Key Features**

* **Workout Logging**
  Record your sets, weights and reps just like a traditional tracker.

* **Social Workout Feed**
  Add friends, follow their progress, and view their workout logs and personal records (PRs).

* **Groups & Communities**
  Create or join workout groups.

* **Leaderboards & Friendly Rivalries**
  Compete within your groups and friends or see who’s topping the charts for specific exercises. Stay motivated by healthy competition.

* **Real-Time PR Alerts**
  Get instant notifications when a friend breaks one of your records pushing you to reclaim your top spot.

* **Form Feedback**
  Upload a video of your set (e.g. pull-ups) and receive analysis for each rep. The system grades your form and offers corrections

---

## Wireframes
[View wireframes](./wireframes/wireframesv3.wt)

The wireframes present the foundational design concepts for the workout logging app, illustrating key user flows like logging workouts, adding friends, joining groups, and uploading videos for form feedback.


## Entity relationship diagram(ERD)
The Entity Relationship Diagram (ERD) illustrates the underlying database structure that powers all features of the workout logging app. Each table represents a key piece of functionality, and the relationships show how data connects.
![picture](/pictures/ERD.png)



### **How the Tables Support the App**

**Users**

* **`users`**: Stores login and account info.


**Workouts & Exercises**

* **`workouts`**, **`exercises`**, **`workout_exercises`**, **`workout_sets`**: Together, these track all workout data down to each set and rep. This allows detailed workout histories and makes form feedback possible by linking videos to individual sets.

**Social Features**

* **`friendships`**: Enables users to connect, follow progress, and engage socially.
* **`groups`** & **`group_member`**: Support communities, friendly rivalries, and leaderboards within groups.

**Personal Records & Motivation**

* **`personal_records`**: Stores each user’s best performances, which are used for leaderboards and to notify friends when someone beats your PR.
* **`record_notifications_sent`**: Ensures that PR alerts aren’t sent repeatedly and keeps a log for transparency.

**Notifications**

* **`notifications`**: Manages all types of real-time alerts, whether it’s a new friend request or PR broken.

**Form Feedback**

* **`set_videos`**: Links uploaded videos to specific sets. The JSON field can store detailed rep-by-rep analysis data and status, supporting  form checks.

**Reference Videos**

* **`reference_videos`**: Stores reference video used for comparison during reference form analysis method. Each reference video is tied to a specific exercise and can include rep data (via a JSON field) like ideal range of motion.

**Subscriptions & Premium Access**

* **`subscriptions`**: Tracks each user’s plan (free, premium, etc.), status (active, trialing, cancelled), and subscription history.
Enables access control to premium features like server-side form feedback and storage of processed videos, and integrates with payment platforms like Stripe.

## Design Validation:

To validate my workout logger app designs, I first created wireframes based on research into existing popular workout apps such as Strong. I analyzed common features and layouts that users find intuitive and effective, such as workout history, and progress tracking.

**Strong start screen:**
<img src="./pictures/strong.png" alt="Description of image" width="300" height="500">

---

### **User Testing**

Once my initial wireframes were ready, I shared them with a user who best represent my target audience, as well as with an experienced developers who could provide expert usability advice.

For real-world insights, I asked a regular gym-goer to test the app’s main features and overall flow during a live screen-sharing session. I guided Tayfun through key tasks to see how easy and intuitive the app felt from a fitness enthusiast’s perspective.

**Tester: Tayfun (17-06-2025)**
**Role:** Regular Gym-Goer
**Wireframes version:** [wireframesv1](./wireframes/wireframesv1.wt)
**Feedback & Improvements:**

* The video upload feature was unclear, it went straight to results after pressing the upload button.
  ➜ Added an extra screen where users can confirm their upload.
* The video upload screen was missing a back button.
  ➜ Added a back button for easier navigation.
* The workout history lacked details like weight used.
  ➜ Added top weight for each exercise in the history view.
* There was no way to edit older workouts.
  ➜ Added screens for editing previous workouts.

These points were addressed in [wireframesv2](./wireframes/wireframesv2.wt)
.

---

To complement the user perspective, I also wanted professional feedback on the flow and usability of the screens.

**Tester: Luuk Weiss (25-06-2025)**
**Role:** Experienced Developer
**Wireframes version:** [wireframesv2](./wireframes/wireframesv2.wt)
**Feedback & Improvements:**

* Suggested improvements for the registration and profile editing screens.
  ➜ Added registration and the option to edit profiles.
* Recommended making the community aspect more prominent.
  ➜ Added the feature to create groups for a stronger sense of community and friendly competition.
* Suggested the possibility to see exercise progression in a graph
  ➜ Added a progression graph to the exercise personal records screen

These points were addressed in [wireframesv3](./wireframes/wireframesv3.wt).

**Tester: Timothy Sealy (14-07-2025)**
**Role:** Experienced Developer
**Wireframes version:** [wireframesv3](./wireframes/wireframesv3.wt)
**Feedback & Improvements:**


* Suggested making the form feedback component more visible and clearly labeled.
➜ Implemented by adding a new table header, "Form Feedback", and replacing the vague "Video" button with a "Feedback" button. This helps users understand they’re receiving actionable insights, not just watching a video.

These points were addressed in [wireframesv3](./wireframes/wireframesv3.wt).

---


## Description of Help Received

During the development of my workout logger app, I received valuable help primarily through feedback from three key individuals. I shared my wireframes with a regular gym-goer, who provided practical insights on usability and suggested improvements such as adding weight details in workout history and enabling edits to past workouts. Additionally, experienced developers reviewed the design and offered expert advice on flow, registration, and enhancing the community/form feedback features. Their feedback played a crucial role in improving the app’s functionality and overall user experience.
