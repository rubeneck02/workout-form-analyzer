## Technical Design


## Introduction
This Technical Design Document outlines the proposed architecture and implementation plan for the Gym logger


## Functional Design
[Functional Desgin](./funtional-design.md)

## Technical overview,
Based on my functional design I created this c4 level 2 model:
![c4 level 2](./c4level2-models/c4level2.png)



## Reasoning chosen technologies

## Frontend App

| **Alternative**       | **Rating** | **What**                                                                   |
| --------------------- | ---------- | -------------------------------------------------------------------------- |
| **Flutter**           | +++        | Single codebase for iOS & Android with near-native performance.            |
|                       | +++        | Rich UI toolkit, good offline and media support, strong community.         |
|                       | -          | App size can be larger; fully custom UI may need extra native feel tweaks. |
| **React Native**      | ++         | Shared JavaScript codebase, large ecosystem, good hot reload.              |
|                       | ++         | larger and mature community.                        |
|                       | --         | Performance can lag behind Flutter for complex UIs.                        |
|                       | -          | Occasional native module compatibility work needed.                        |
| **Ionic + Capacitor** | +          | Uses web tech (HTML, CSS, JS), fast for simple apps, easy learning curve.  |
|                       | +          | Large library of prebuilt UI components; easy to plug into web workflows.  |
|                       | -          | Native look and feel needs extra effort for polished results.              |


- Choice: Flutter

- Motivation:
    - Uses Dart, compiles to native ARM code for both iOS & Android, no JS bridge, which means better performance and smoother UI.


Recources:
* [flutter docs](https://docs.flutter.dev/)
* [flutter vs react native](https://dashdevs.com/blog/cross-platform-mobile-development-overview-flutter-vs-react-native-development-comparison-and-performance-checks/)
---

## Backend API

| **Alternative**           | **Rating** | **What**                                                                                           |
| ------------------------- | ---------- | -------------------------------------------------------------------------------------------------- |
| **Node.js + Express**     | +++        | Lightweight, fast, with a huge JavaScript ecosystem ideal for building REST APIs   |
|                           | +++        | Mature libraries for authentication, and more.              |
|                           | -          | Single-threaded nature requires additional workarounds for CPU-intensive tasks.                    |
|                           | --         | Backend language differs from frontend (Dart) and video analysis (Python).                         |
| **Python + FastAPI**      | +++        | Modern, async-first Python framework great for IO-bound workloads and fast API development.        |
|                           | +++        | Shares Python ecosystem with your video analysis components, easing integration.                   |
|                           | ++        | Built-in automatic interactive API docs (Swagger UI) and strong validation/testing support.        |
|                           | -          | Less “batteries included” compared to Django for admin interfaces and complex CRUD operations.     |
| **Django REST Framework** | ++         | Full-featured Python web framework with built-in ORM, authentication, and admin panel.             |
|                           | ++         | Suitable for backend management and background task support.                                       |
|                           | -          | Heavier and less suited to highly async workloads; more setup required for API-only apps.          |
| **Spring Boot (Java)**    | ++         | Enterprise-grade, scalable Java framework with extensive tooling for security and background jobs. |
|                           | ++         | Suitable for large backend APIs in robust production environments.                                 |
|                           | --          | Verbose configuration and less synergy with Python-based video analysis; heavier setup.            |


- Choice: FastAPI
- Motivation
    - Combines high performance with modern async capabilities, making it ideal for efficiently handling numerous concurrent API requests.

    - Shares the same Python ecosystem as the server-side form analysis, simplifying integration and maintenance.

    - Lighter and less heavy than Django, offering more flexibility and faster development.


Recources:
* [FastApi](https://fastapi.tiangolo.com/)
* [Django](https://www.djangoproject.com/)
* [fastApi vs Django](https://betterstack.com/community/guides/scaling-python/django-vs-fastapi/)
---

## Video Analysis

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

- Choice: MediaPipe

- Motivation:
    - **Efficient & Lightweight:** BlazePose is optimized for real-time mobile use, requiring less compute power than alternatives.
    - **Flutter Support:** Official and community Dart packages (flutter_mediapipe) enable smooth Flutter integration.
    - **Easy Setup:** Well-documented with examples, allowing quick implementation and faster development.

Resources:
* [Comparison of MediaPipe, YOLOv7, Torchvision, and OpenPose](https://www.youtube.com/watch?v=uedp3CnXWmM)
* [In-depth comparison between MediaPipe and YOLOv7](https://www.youtube.com/watch?v=hCJIU0pOl5g)
* [flutter_mediapipe](https://pub.dev/packages/flutter_mediapipe)
* [ultralytics_yolo](https://pub.dev/packages/ultralytics_yolo)

## Database

| **Alternative**     | **Rating** | **What**                                                                                     |
| ------------------- | ---------- | -------------------------------------------------------------------------------------------- |
| **PostgreSQL**      | +++        | Powerful relational DB with rich data types (JSONB, arrays) and strong ACID guarantees.      |
|                     | +++        | Excellent support for JSON, full-text search.                    |
|                     | ++         | Fully SQL-compliant with advanced query capabilities. |
|                     | ++         | Great ecosystem and wide cloud & hosting support.                                            |
|                     | -          | Slightly more complex to tune at massive scale than some NoSQL options.                      |
| **MySQL**           | ++         | Popular, fast for read-heavy workloads, easy setup.                                          |
|                     | ++         | Great ecosystem with wide cloud & hosting support.                                           |
|                     | -          | Weaker JSON and full-text search support compared to PostgreSQL.                             |
| **MongoDB (NoSQL)** | ++         | Flexible document store, easy to iterate on changing data models.                            |
|                     | ++         | Built-in horizontal scaling with replica sets and sharding.                                  |
|                     | ---        | Less suitable for strongly relational or transactional workout data.                         |

- Choice: PostgreSQL
- Motivation:
    - Better JSON support: Native JSONB storage and indexing means you can store flexible data (like video analysis metadata) while still querying it efficiently, this is more powerful and performant than MySQL’s JSON features 

    - Richer queries & analytics: Fully SQL-compliant with materialized views, window functions, and better join/aggregate support than MySQL, ideal for leaderboards and user stats.

    - Proven scalability & integrity: Robust ACID guarantees, powerful replication, and mature scaling options handle high user volumes reliably

Resource:
* [postgresql vs mysql](https://www.enterprisedb.com/blog/postgresql-vs-mysql-360-degree-comparison-syntax-performance-scalability-and-features?lang=en)

---

## Video Storage

| Alternative          | Rating | What                                                                                                             |
| -------------------- | ------ | ---------------------------------------------------------------------------------------------------------------- |
| **AWS S3**           | +++    | Industry-leading object storage with 11 nines durability and global data replication.                            |
|                      | +++    | Fine-grained IAM policies, event triggers (Lambda), lifecycle management, and extensive global reach.            |
|                      | ++     | Excellent SDK support for Python (FastAPI) and Flutter (pre-signed URLs) enabling seamless integration.          |
|                      | -      | Complex IAM/user roles setup; cold-tier pricing can be costly if not managed carefully.                          |
| **Firebase Storage** | ++     | Built on Google Cloud Storage with simple tooling and minimal configuration.                                     |
|                      | ++     | Easy Flutter integration, ideal for quick development and small to medium mobile workloads.                      |
|                      | -      | Limited flexibility outside Firebase ecosystem; less suited for heavy or large-scale video storage.              |
|                      | -      | Performance and scalability not optimized for enterprise or large video workloads.                               |
| **Cloudflare R2**    | +++     | S3-compatible object storage with **no egress fees**, reducing bandwidth costs.                                  |
|                      | +      | Integrated with Cloudflare’s global network for fast public video delivery and edge caching.                     |
|                      | -      | Limited native tooling compared to AWS; newer ecosystem with fewer enterprise-grade features.                    |
|                      | ---    | Lacks built-in compute/events like AWS Lambda triggers for automated workflows.                                  |
| **Backblaze B2**     | ++     | Affordable and straightforward S3-compatible object storage with simple pricing.                                 |
|                      | +      | Easy integration with FastAPI or backend jobs; cost-effective for budget-conscious projects.                     |
|                      | -      | Slightly slower global performance compared to AWS; may need additional CDN for optimal video delivery at scale. |
|                      | ---    | No native compute or event triggers; limited advanced feature set.                                               |

- Choice: AWS S3
- Motivation:
  * **Proven enterprise-grade scalability and durability:** AWS S3 offers industry-leading 11 nines of durability and global data replication, ensuring that workout videos remain safe, highly available, and reliable even as user demand grows and workloads scale.

  * **Global presence with optimized latency:** Leveraging AWS’s extensive global infrastructure and CloudFront CDN, S3 delivers fast, low-latency video playback anywhere in the world, providing a seamless user experience regardless of location.

  * **Comprehensive ecosystem and seamless integration:** AWS S3 provides robust SDK support for both Python (FastAPI backend) and Flutter (mobile frontend), simplifying development and maintenance. Its integration with AWS services also enables powerful features like fine-grained access control and event-driven workflows (e.g., Lambda triggers) that others lack.

  * While simpler options like Firebase Storage may suit smaller apps, and Cloudflare R2 offers attractive no-egress-fee pricing, AWS S3’s unmatched reliability, scalability, and feature set make it the ideal long-term choice for managing and serving workout videos at scale.

Resource:
* [AWS s3](https://aws.amazon.com/s3/)
* [Cloudflare R2](https://www.cloudflare.com/nl-nl/developer-platform/products/r2/)

---


## Authentication
| Alternative                 | Rating | What                                                                                                        |
| --------------------------- | ------ | ----------------------------------------------------------------------------------------------------------- |
| **Firebase Authentication** | +++    | Easy-to-use authentication with social logins, email/password, sign-in options.   |
|                             | +++    | Seamless Flutter integration and good SDK support for backend (FastAPI via Firebase Admin SDK).             |
|                             | ++     | Built-in support for multi-factor authentication (MFA), user management, and secure token handling.         |
|                             | -      | Limited customization compared to full OAuth2 providers; some vendor lock-in within Firebase ecosystem.     |
| **Auth0**                   | ++     | Comprehensive authentication platform supporting OAuth2, OpenID Connect, social logins, and enterprise SSO. |
|                             | ++     | Highly customizable rules, hooks, and extensible flows; strong security compliance.                         |
|                             | ++     | Good SDKs for Python and Flutter, but slightly more complex to set up than Firebase.                        |                                |
| **AWS Cognito**             | ++     | Deeply integrated with AWS ecosystem; supports OAuth2, SAML, social logins, and user pools.                 |
|                             | ++     | Scalable and secure with fine-grained access controls and MFA support.                                      |
|                             | +      | Decent SDK support but less straightforward integration for Flutter compared to Firebase.                   |
|                             | -      | Steeper learning curve; complex configuration and documentation.                                            |


- Choice: Firebase Authentication
- Motivation:
    -  **Seamless Flutter Integration:** Firebase Auth is natively supported and optimized for Flutter, enabling faster, smoother development and easier maintenance.

Resource:
* [Firebase Authentication](https://firebase.google.com/docs/auth)
* [auth0](https://auth0.com/)

---

## Notification Service

| **Alternative**                                   | **Rating** | **What**                                                                    |
| ------------------------------------------------- | ---------- | --------------------------------------------------------------------------- |
| **Firebase Cloud Messaging (FCM)**                | +++        | Free, reliable push notification service for Android/iOS/web.               |
|                                                   | +++        | Built-in integration with Firebase Auth, excellent Flutter support.         |
|                                                   | ++         | Supports topics, device tokens, and high-throughput delivery.               |
|                                                   | -          | Tied to Google ecosystem, limited debugging/observability.                  |
| **OneSignal**                                     | +++        | Full-featured push service with web UI, analytics, and cross-platform SDKs. |
|                                                   | ++         | Good Flutter support, supports segmentation and scheduling.                 |
|                                                   | -          | Free tier has limits, advanced features locked behind paywall.              |
|                                                   | -          | Some data privacy concerns for regulated apps.                              |
| **AWS SNS (Simple Notification Service)**         | ++         | Scalable, reliable push notification system supporting multiple platforms.  |
|                                                   | ++         | Integrates well in AWS-native architectures.                                |
|                                                   | -          | More setup/configuration effort, limited direct Flutter support.            |
|                                                   | -          | Lacks high-level features (e.g., segmentation, analytics) out-of-the-box.   |
| **Pusher Beams**                                  | ++         | Real-time and push notification platform with good developer experience.    |
|                                                   | ++         | Supports rich push, user-level notifications, decent Flutter SDK.           |
|                                                   | -          | Paid-only after generous free tier; less community support.                 |
|                                                   | -          | Limited extensibility compared to open platforms.                           |

- Choice: Firebase Cloud Messaging (FCM)

- Motivation:
    - First-class integration with Flutter, Firebase Auth, and the mobile ecosystem.

    - Free and reliable push infrastructure backed by Google.

Resource:
* [Firebase Cloud Messaging](https://firebase.google.com/docs/cloud-messaging)

---

## Mobile Payment Services

| **Alternative** | **Rating** | **What**                                                                                       |
| --------------- | ---------- | ---------------------------------------------------------------------------------------------- |
| **Stripe**      | +++        | Global leader with broad support for cards, wallets (Apple Pay, Google Pay), and more.         |
|                 | +++        | Excellent SDKs for Python backend and Flutter frontend, extensive documentation and ecosystem. |
|                 | ++         | Advanced features: subscriptions, invoicing, fraud detection, and multi-currency support.      |
|                 | -          | Slightly more complex to configure; fees can be higher for some payment types.                 |
| **Mollie**      | ++         | Great European coverage, supports many local payment methods.          |
|                 | ++         | Simple pricing, easy setup, good SDKs for backend/frontend integration.                        |
|                 | -          | Less strong global markets; fewer payment methods outside Europe.                  |
| **PayPal**      | ++         | Very popular globally; supports quick checkout and subscriptions.                              |
|                 | +          | Easy to add but backend SDKs are less feature-rich compared to Stripe.                         |
|                 | -          | Higher fees, inconsistent user experience on mobile apps.                                      |


- Choice: Stripe
- motivation:
    - **Truly global payment platform:** Supports payments in 135+ currencies, multiple countries, and many payment methods worldwide.

    - **Comprehensive developer tools:** Excellent SDK support for both backend (Python/FastAPI) and frontend (Flutter), with extensive documentation, libraries, and community.

Rsources
* [Stripe](https://stripe.com/nl)
* [Mollie](https://www.mollie.com/nl/)

---

##  scalability and reliability

[c4 level 2 scalable](./c4level2-models/c4level2scalable.puml)

```plantuml
@startuml
!include https://raw.githubusercontent.com/plantuml-stdlib/C4-PlantUML/master/C4_Container.puml

LAYOUT_WITH_LEGEND()

title C4 Level 2 (Scalable & Reliable FastAPI Architecture)

Person(user, "Fitness Enthusiast", "A user tracking workouts and connecting with friends.")

System_Boundary(fitnessTracker, "Fitness Workout Tracker Application") {
    Container(app, "Mobile App", "Flutter + MediaPipe", "Cross-platform app for workout logging, social feed, video upload, profile management, and on-device video analysis.")

    Container(lb, "API Load Balancer", "AWS Application Load Balancer (ALB)", "Routes HTTPS requests to FastAPI containers running on AWS Fargate. Supports auto-scaling, health checks, and secure traffic management.")

    Container(apiService, "API Service", "FastAPI (AWS Fargate)", "Handles all client logic, including workouts, social features, etc.")
    
    Container(primaryDB, "Workout Database (Primary)", "PostgreSQL", "Handles all writes for user data, workout logs, and social connections.")
    
    Container(readReplicas, "Workout Database (Read Replicas)", "PostgreSQL Replicas", "Serve read queries to scale read performance and reduce load on primary.")
    
    Container(queue, "Message Queue", "Redis Queue", "Queues video processing jobs asynchronously.")

    Container(videoWorker, "Video Analysis Workers", "AWS Fargate + MediaPipe", "Auto-scaling container workers process videos from the queue and send results to the API Service.")
}

System_Ext(videoStorage, "Video Storage", "AWS S3", "Stores raw and processed workout videos.")
System_Ext(cdn, "Content Delivery Network (CDN)", "CloudFront", "Delivers workout videos globally with low latency.")
System_Ext(externalAuth, "Firebase Authentication", "OAuth2", "Handles user identity and authentication.")
System_Ext(notificationService, "Firebase Cloud Messaging", "FCM", "Sends real-time notifications to users.")
System_Ext(payment, "External Payment Service", "Stripe / PayPal", "Handles user payments and subscriptions.")
System_Ext(monitoring, "Monitoring & Alerting", "AWS CloudWatch + Logging", "Monitors system health, metrics, logs, and triggers alerts to ensure scalability and reliability.")

' Relationships
Rel(user, app, "Uses", "HTTPS")
Rel(app, lb, "Connects to", "HTTPS")
Rel(lb, apiService, "Distributes requests", "Load Balanced")
Rel(app, videoStorage, "Uploads video using pre-signed URL", "HTTPS / S3 API")


Rel(apiService, primaryDB, "Writes data", "SQL")
Rel(apiService, readReplicas, "Reads data", "SQL")
Rel(primaryDB, readReplicas, "Replicates data to", "Streaming replication")

Rel(apiService, queue, "Enqueues video processing jobs", "Redis")
Rel(queue, videoWorker, "Triggers job processing", "Redis Subscription")
Rel(videoWorker, videoStorage, "Reads & writes video files", "HTTPS / S3 API")

Rel(videoWorker, apiService, "Sends processed results", "HTTPS / REST API")

Rel(apiService, notificationService, "Triggers push notifications", "HTTPS / FCM API")
Rel(notificationService, app, "Delivers updates", "Firebase SDK")

Rel(videoStorage, cdn, "Serves videos through", "HTTPS")
Rel(app, cdn, "Streams videos", "HTTPS")

Rel(app, externalAuth, "Authenticates via Firebase SDK", "OAuth2")
Rel(apiService, externalAuth, "Verifies ID tokens", "Firebase Admin SDK")
Rel(apiService, payment, "Processes payments and subscriptions", "HTTPS / REST API")
Rel(app, payment, "Initiates payment flows", "HTTPS")

Rel(monitoring, fitnessTracker, "Monitors overall system health and performance", "CloudWatch Metrics and Logs")

@enduml

```


### **The Bottleneck: Server-Side Video Analysis**

As usage grows, one of the first components to become a bottleneck is **video analysis**. When users upload workout videos for form analysis, those videos (e.g 30 seconds or longer) require real-time processing with **MediaPipe**, which is computationally heavy and time-consuming. A single video could take **30–40 seconds** for a 30 seconds video to process server-side. If the API tried to process this synchronously, it would:

* Block the request cycle for too long.
* Consume too many server resources.
* Delay responses for other users.

**Solution: Asynchronous Processing with a Message Queue**
To solve this, we decouple video processing from the main API flow using **asynchronous task handling with a message queue**.

#### Why Redis Queue?

Redis Queue (RQ) is a lightweight, Python-native background task library built on Redis. It’s chosen because:

* It’s **easy to integrate** with FastAPI.
* Has **low overhead** and is ideal for task queues that don’t need complex routing or protocols.
* Runs reliably with **minimal configuration** for simple job dispatching and retry logic.

With RQ in place:

* The API **immediately queues** each video analysis job after upload.
* The **video analysis happens separately**, without holding up the request cycle.

---

### **Processing Engine: Autoscaled Workers on AWS Fargate (ECS)**

The actual video processing is handled by a **pool of worker containers**, running on **AWS Fargate with ECS**. This setup offers:

* **Scalability on demand**: Fargate spins up containers automatically based on queue size.
* **No infrastructure to manage**: No EC2 provisioning, patching, or scaling logic.
* **Precise control** over CPU/memory: Each worker can be sized to handle MediaPipe reliably.
* **Cost-efficient billing**: You only pay for container time while processing jobs.

These workers are preloaded with MediaPipe and video decoding tools, and once started, they:

* Fetch the video file from storage (e.g., S3).
* Run the analysis pipeline.
* Store the results and optionally trigger a notification to the user.

Since this is resource-heavy and costly, it’s offered behind a paywall. Free users process videos on their devices.

---

### **Scaling Reads: Primary/Replica Database Architecture**

As more users access the app, the volume of **read operations** increases sharply (feeds, workout logs, friend activity, etc.).

To prevent overloading the database:

* A **PostgreSQL read replica** setup is introduced:

  * The **primary database** handles all **writes** (e.g., user updates, logs).
  * Multiple **read replicas** handle **reads** (e.g., viewing history, stats).
* This improves performance without compromising data integrity.

While this setup scales read operations well by distributing the load across replicas, write operations still go to the primary and can become a bottleneck if write volume grows too large.

To mitigate write bottlenecks:

- Consider partitioning or sharding if needed for extreme scale.

By separating reads and writes and optimizing writes, the system maintains performance and data integrity under heavy load.

---

### **Scaling API Requests: Load Balancer and Horizontal Scaling**

As user traffic grows, the app needs to handle many more incoming API requests simultaneously.

To manage this load efficiently:

* An **AWS Application Load Balancer (ALB)** is placed in front of the FastAPI services.
* The ALB distributes incoming requests evenly across **API instances running on AWS ECS with Fargate**.
* This container-based approach eliminates the need to manage servers, while enabling flexible scaling.

This setup ensures:

* **High availability** — ALB automatically routes traffic away from unhealthy containers.
* **Elastic scalability** — ECS with Fargate launches more containers as traffic grows, and shuts them down when load decreases.
* **Minimal operational overhead** — No EC2 provisioning or patching; AWS handles the infrastructure.

By combining ALB with ECS Fargate, the system achieves **resilient, low-maintenance, and auto-scalable API handling**, ideal for fast-moving and growing applications.


---

### **Fast Global Video Playback: CDN Integration**

Workout videos are stored in **AWS S3**, but directly serving videos from S3 can:

* Be slower for users far from the storage region.
* Increase cost due to repeated access.

To fix this:

* A **CDN**, specifically **Amazon CloudFront**, is placed in front of S3.
* Frequently accessed videos are **cached at edge locations** around the world.

Why CloudFront?

* Seamlessly integrates with **S3**, reducing setup overhead.
* Deep AWS integration makes it easier to manage **IAM roles**, **cache invalidation**, and **signed URLs**.
* Offers strong performance and security controls (e.g., geo-restrictions, origin access control).

This results in:

* **Lower latency** playback for users globally.
* **Reduced load** on S3 and bandwidth costs.

---

### **Notifications Stay Fast and Reliable**

Notifications for PRs, comments, and other interactions are handled via **Firebase Cloud Messaging (FCM)**, which:

* Integrates directly with the app.
* Scales automatically.
* Requires minimal backend maintenance.

Even under heavy user activity, users receive **instant push notifications** without delay.

---

### **Monitoring and Alerting for Scalability and Reliability**

To maintain system health and quickly detect issues as traffic grows:

* Use **AWS CloudWatch** to monitor CPU, memory, and network metrics for ECS containers running API and video workers.
* Configure **ALB health checks** to route traffic only to healthy API instances and alert on failures.
* Monitor **PostgreSQL performance** (query latency, replication lag) to identify database bottlenecks early.
* Track **Redis queue length and job success rates** to ensure video processing keeps pace with demand.
* Collect and analyze **application logs and metrics** for error rates, latency, and throughput using centralized logging tools.
* Set up **alerts on key metrics** to notify engineers of anomalies or resource saturation before they impact users.

These monitoring and alerting practices help ensure the system stays reliable and scales smoothly under heavy load.

---

## Summary

| **Component**               | **Scalability Challenge**                               | **Solution**                                                                                      | **Benefits**                                                |
| --------------------------- | ------------------------------------------------------- | ------------------------------------------------------------------------------------------------- | ----------------------------------------------------------- |
| **Video Analysis**          | CPU-heavy, long processing times block API requests     | Async processing via Redis Queue + Autoscaled AWS Fargate video workers                           | Non-blocking API, scalable      |
| **Database Reads/Writes**   | High read volume can overload DB; writes bottleneck     | PostgreSQL primary for writes + multiple read replicas for reads; consider sharding if needed     | Improved read throughput, data integrity, write scaling     |
| **API Request Handling**    | Increasing concurrent API requests                      | AWS ALB load balancer + horizontally autoscaled FastAPI ECS Fargate containers                    | High availability, elastic scalability, low ops effort      |
| **Video Playback Delivery** | Latency and cost serving videos directly from S3        | Amazon CloudFront CDN caching videos at edge locations                                            | Low latency playback, reduced S3 load and bandwidth         |
| **Notifications**           | Fast, reliable delivery under heavy user activity       | Firebase Cloud Messaging (FCM)                                                                    | Instant push notifications, auto-scaling                    |
| **Monitoring & Alerting**   | Detecting bottlenecks, failures, and performance issues | AWS CloudWatch for metrics/logs, ALB health checks, DB monitoring, Redis queue monitoring, alerts | Early issue detection, maintain reliability, smooth scaling |

---

## **Security Between System Components**

**Authentication and Authorization**

* **Firebase Authentication** manages user identity securely, providing OAuth2 tokens used by the app to authenticate API requests.
* API endpoints validate these tokens, ensuring only authorized users can access or modify data.
* Role-based access controls (RBAC) restrict user permissions, limiting sensitive actions to appropriate users.

**Network Security and Encryption**

* All client-server and inter-service communications occur over **HTTPS/TLS**, protecting data in transit from eavesdropping or tampering.
* Internal service communications between API, message queue, and workers occur within a secured Virtual Private Cloud (VPC) on AWS, restricting access via security groups and network ACLs.
* Access to databases (primary and replicas) is restricted by IP whitelisting and secured with SSL connections.

**Data Storage Security**

* Workout videos stored in **AWS S3** buckets are secured using **bucket policies and IAM roles**, ensuring only authorized services (e.g., video workers) can read or write data.
* S3 access is further restricted by **CloudFront Origin Access Identity (OAI)**, preventing direct public access to video files.
* Database credentials and API keys are stored securely using AWS Secrets Manager or Parameter Store, never hardcoded in code.

**Message Queue Security**

* Redis Queue operates within the secured VPC environment with access restricted to the API service and worker containers.
* Redis connections require authentication and encryption (TLS) to prevent unauthorized access.

**Load Balancer and API Gateway Security**

* The **AWS Application Load Balancer (ALB)** enforces HTTPS and can integrate with AWS Web Application Firewall (WAF) to protect against common web exploits such as SQL injection and cross-site scripting (XSS).
* ALB health checks ensure only healthy, authorized API instances receive traffic.

**Third-party Integrations**

* Payment processing (Stripe) interactions happen over secure HTTPS channels, with strict validation of webhook signatures to prevent spoofing.
* Notifications via Firebase Cloud Messaging utilize secure tokens, ensuring push messages are delivered only to legitimate devices.

**Monitoring and Incident Response**

* Monitoring tools (AWS CloudWatch, centralized logging) track security events and anomalous activity.
* Alerts are configured for unusual behavior such as failed login attempts or unexpected API errors, enabling rapid response.

---

## Description of Help Received

* **Open Source Libraries and Tools:** Used lots of open source libraries and tools that sped up development and gave me reliable, well-tested features.

* **Comparison Articles:** Read detailed comparison articles that helped me pick the best technologies and frameworks for each part of the system.

* **YouTube Videos:** Watched helpful videos that explained key concepts clearly and showed practical examples, which made it easier to understand the tech and how to deploy it.

* **Feedback from Teacher:** Got useful feedback and advice from my teacher, Timothy, which helped me improve the design, make things clearer, and gave me handy tips.


