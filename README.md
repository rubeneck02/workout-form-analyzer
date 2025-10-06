# Smart Workout Tracker with AI Form Analysis

A comprehensive fitness tracking application that combines social features with AI-powered video analysis to provide real-time form feedback on strength exercises. This project demonstrates full-stack system design, from user research and wireframing to scalable cloud architecture and working ML prototypes.

![Project Status](https://img.shields.io/badge/status-prototype-blue)
![Python](https://img.shields.io/badge/python-3.10-blue)
![Flutter](https://img.shields.io/badge/flutter-planned-lightgrey)
![FastAPI](https://img.shields.io/badge/FastAPI-planned-lightgrey)

---

## 📋 Table of Contents

- [Overview](#overview)
- [Key Features](#key-features)
- [Tech Stack](#tech-stack)
- [Architecture](#architecture)
- [AI Form Analysis](#ai-form-analysis)
- [Documentation](#documentation)
- [Prototypes](#prototypes)
- [Performance](#performance)
- [Getting Started](#getting-started)
- [Project Highlights](#project-highlights)

---

## 🎯 Overview

Most gym logging apps are passive notebooks, you log sets, reps, and weights, but receive no feedback on form or motivation to improve. This project addresses that gap by creating a **smart, social workout tracker** that:

- **Analyzes your form** using computer vision (MediaPipe)
- **Connects you with friends** through social feeds and leaderboards
- **Motivates through competition** with PR alerts and group challenges
- **Scales efficiently** with cloud-native architecture

This repository contains comprehensive design documentation, architecture diagrams, and working Python prototypes demonstrating the form analysis system.

---

## ✨ Key Features

### Social & Motivation
- **Workout Feed**: Follow friends' progress and PRs
- **Groups & Communities**: Create workout groups for friendly competition
- **Leaderboards**: Compete on specific exercises within your circle
- **Real-Time PR Alerts**: Get notified when friends break your records

### AI Form Feedback
- **Video Analysis**: Upload workout videos for rep-by-rep form analysis
- **Automated Scoring**: Receive numeric scores (0-10) with feedback
- **Common Fault Detection**: Identifies issues like incomplete ROM, asymmetry, and kipping
- **Two Analysis Modes**:
  - **On-Device Processing**: Real-time feedback (free)
  - **Server-Side Processing**: Enhanced analysis with video storage (premium)

### Technical Features
- **Cross-Platform**: Flutter mobile app (iOS & Android)
- **Scalable Backend**: FastAPI with auto-scaling workers
- **Secure Storage**: AWS S3 with CloudFront CDN
- **Real-Time Notifications**: Firebase Cloud Messaging

---

## 🛠 Tech Stack

### Frontend
- **Flutter** - Cross-platform mobile framework
- **MediaPipe** - On-device pose estimation

### Backend
- **FastAPI** - Modern async Python API framework
- **PostgreSQL** - Primary database with read replicas
- **Redis Queue** - Asynchronous video processing
- **AWS ECS (Fargate)** - Auto-scaling containerized workers

### Infrastructure & Services
- **AWS S3** - Video storage
- **CloudFront** - Global CDN for video delivery
- **Firebase Auth** - User authentication
- **Firebase Cloud Messaging** - Push notifications
- **Stripe** - Payment processing

### AI/ML
- **MediaPipe BlazePose** - Pose estimation and landmark tracking
- **OpenCV** - Video processing
- **NumPy** - Numerical computations

---

## 🏗 Architecture

### System Overview (C4 Level 2)

The application follows a scalable, cloud-native architecture:

```
┌─────────────┐
│ Mobile App  │ (Flutter + MediaPipe)
│ (iOS/Android)│
└──────┬──────┘
       │ HTTPS
       ▼
┌─────────────────────────────────────────┐
│   AWS Application Load Balancer (ALB)   │
└──────────────┬──────────────────────────┘
               │
        ┌──────┴──────┐
        ▼             ▼
   ┌────────┐    ┌────────┐
   │FastAPI │    │FastAPI │  (Auto-scaled on ECS Fargate)
   │Service │    │Service │
   └───┬────┘    └───┬────┘
       │             │
       ├─────────────┤
       ▼             ▼
┌──────────────────────────┐
│ PostgreSQL (Primary)     │ ──► Read Replicas
└──────────────────────────┘
       │
       ▼
┌──────────────────────────┐
│   Redis Queue (RQ)       │
└──────────────────────────┘
       │
       ▼
┌──────────────────────────┐
│ Video Analysis Workers   │ (MediaPipe on Fargate)
│ (Auto-scaled)            │
└──────────────────────────┘
       │
       ▼
┌──────────────────────────┐
│   AWS S3 + CloudFront    │
└──────────────────────────┘
```

### Scalability Features

- **Load Balancing**: ALB distributes traffic across multiple API instances
- **Database Scaling**: Primary/replica setup separates writes and reads
- **Async Processing**: Video analysis offloaded to worker queue
- **Auto-Scaling**: ECS Fargate scales containers based on demand
- **CDN Caching**: CloudFront reduces latency and S3 load globally

See [technical-design.md](./technical-design.md) for detailed architecture decisions and comparisons.

---

## 🤖 AI Form Analysis

### How It Works

The form analysis system uses **MediaPipe BlazePose** to track 33 body landmarks in real-time, then applies biomechanical rules to detect common form faults.

#### For Pull-Ups, the System Detects:

1. **Bottom Extension** - Arms not fully extended (elbow angle check)
2. **Top Position** - Chin not reaching above bar (Y-axis or elbow angle)
3. **Asymmetry** - Uneven pulling (left/right elbow angle difference)
4. **Kipping** - Excessive leg swing (knee-to-hip convergence)

### Scoring System

Each rep starts at **10.0 points** with deductions for faults:

| Fault | Deduction | Severity |
|-------|-----------|----------|
| Chin not above bar | -3.3 pts | Major (incomplete ROM) |
| Arms not fully extended | -3.3 pts | Major (incomplete ROM) |
| Leg kipping | -1.67 pts | Moderate (lack of control) |
| Left/right asymmetry | -1.67 pts | Moderate (imbalance) |

### Two Prototype Approaches

#### **Prototype 1: No Reference Video**
- **Pros**: Simple, no setup required
- **Cons**: Stricter camera placement (bar height, centered)
- **Best for**: Controlled environments with proper setup

#### **Prototype 2: With Reference Video**
- **Pros**: Flexible camera angles, custom ROM standards
- **Cons**: Requires reference video upload
- **Best for**: Varied filming conditions, personalized standards

### Validation Results

Testing across multiple scenarios showed:
- **>80% agreement** with human scorers on rep counting
- **Accurate fault detection** for major form issues
- **Real-time performance** on modern devices (27-55s for 20s video)

See [problem-solving.md](./problem-solving.md) for detailed testing results and video examples.

---

## 📚 Documentation

This project includes comprehensive documentation covering the entire development lifecycle:

### 1. [Functional Design](./funtional-design.md)
- Problem statement and solution overview
- Key features and user flows
- Entity Relationship Diagram (ERD)
- Wireframes (3 iterations, created with [WireText](https://marketplace.visualstudio.com/items?itemName=SaxionSD.wiretext))
- User testing feedback and improvements

### 2. [Technical Design](./technical-design.md)
- Technology stack evaluation and selection
- System architecture (C4 diagrams)
- Scalability and reliability strategies
- Security considerations
- Infrastructure planning

### 3. [Problem Solving](./problem-solving.md)
- AI form analysis research and methodology
- Prototype design and implementation
- Testing approach and results
- Performance benchmarks (time/space complexity)
- Future expansion possibilities

---

## 🔬 Prototypes

Working Python prototypes demonstrate the video analysis system:

### Demo

![Demo](./demo.gif)

*Real-time pull-up form analysis showing body landmarks, angle measurements, and live scoring*

### Example Output

Running the prototype on a test video produces detailed rep-by-rep analysis:

```bash
$ python proto-no-ref.py

Summary of Pull-Up Reps:
Rep  1: Score: 10.0/10 | Min: 51.8°, Max: 180.0°, Max Asymmetry: 7.7°, Kipping Ratio: 0.19
  ↳ Reason: ✅ Top reached (mouth above hand) | ✅ Full extension | ✅ Arms symmetrical at top | ✅ No kipping (knee swing minimal)
  ↳ Breakdown: Top: 3.33, Bottom ROM: 3.33, Asymmetry: 1.67, Kipping: 1.67

Rep  2: Score: 10.0/10 | Min: 48.3°, Max: 178.4°, Max Asymmetry: 13.8°, Kipping Ratio: 0.20
  ↳ Reason: ✅ Top reached (mouth above hand) | ✅ Full extension | ✅ Arms symmetrical at top | ✅ No kipping (knee swing minimal)
  ↳ Breakdown: Top: 3.33, Bottom ROM: 3.33, Asymmetry: 1.67, Kipping: 1.67

Rep  3: Score: 6.7/10 | Min: 60.1°, Max: 179.8°, Max Asymmetry: 0.0°, Kipping Ratio: 0.15
  ↳ Reason: ❌ Top not reached (mouth below hand) | ✅ Full extension | ✅ Arms symmetrical at top | ✅ No kipping (knee swing minimal)
  ↳ Breakdown: Top: 0.00, Bottom ROM: 3.33, Asymmetry: 1.67, Kipping: 1.67

Overall Average Score: 8.9/10
Total processing time: 13.34 seconds
```

The system provides:
- **Per-rep scoring** (0-10 scale) with detailed metrics
- **Real-time feedback** on form issues (ROM, asymmetry, kipping)
- **Visual overlays** showing body landmarks and angles (live mode)
- **Breakdown by category** showing exactly where points were lost

---

### Available Prototypes

| File | Description | Use Case |
|------|-------------|----------|
| `proto-no-ref.py` | Real-time analysis without reference | Live feedback on device |
| `proto-no-ref-export.py` | Export variant without reference | Server-side processing |
| `proto-ref.py` | Real-time analysis with reference | Flexible camera angles |
| `proto-ref-export.py` | Export variant with reference | Custom ROM standards |

### Requirements

```bash
Python 3.10+
opencv-python
mediapipe
numpy
```

### Quick Start

```bash
# Navigate to prototype directory
cd prototype

# Install dependencies
pip install opencv-python mediapipe numpy

# Run prototype (example)
python proto-no-ref.py
```

**Note**: Update the video path in the script to point to your test video.

---

## ⚡ Performance

### Time Complexity
- **Per frame**: O(P) where P = number of pixels (MediaPipe inference)
- **Total**: O(F × P) where F = number of frames

### Benchmark Results (20s video, 1080p, 30fps)

| Device | CPU | Processing Time | Mode |
|--------|-----|----------------|------|
| Desktop (Ryzen 3700X) | - | 27.52s | Live |
| Desktop (Ryzen 3700X) | - | 26.21s | Export |
| Laptop (i5-3437U) | - | 53.41s | Live |
| Laptop (i5-3437U) | - | 64.95s | Export |

**Optimization**: Compressing to 720p reduces processing time by ~15-17% with no accuracy loss.

### Space Complexity
- **JSON output**: ~0.5-6 KB per video
- **Annotated video**: ~2-20 MB at 720p

---

## 🚀 Getting Started

### Prerequisites

- Python 3.10+
- Webcam or video files for testing

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/smart-workout-app.git
   cd smart-workout-app
   ```

2. **Set up Python environment**
   ```bash
   cd prototype
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   pip install opencv-python mediapipe numpy
   ```

3. **Run a prototype**
   ```bash
   python proto-no-ref.py
   ```

### Testing with Your Own Videos

1. Record a video following the core requirements:
   - Single person in frame
   - Full body visible throughout
   - High contrast clothing
   - Start and end in same position

2. Update the video path in the prototype script:
   ```python
   cap = cv2.VideoCapture('path/to/your/video.mp4')
   ```

3. Run the script and review the analysis output

---

## 🎓 Project Highlights

### Research & Design Process
- ✅ **Comparative analysis** of 4+ pose estimation frameworks
- ✅ **User testing** with 3 iterations of wireframes
- ✅ **Technology evaluation** across 20+ alternatives
- ✅ **Performance benchmarking** on multiple devices

### Technical Achievements
- ✅ **Working ML prototypes** with >80% accuracy
- ✅ **Scalable cloud architecture** design
- ✅ **Real-time video processing** on consumer hardware
- ✅ **Comprehensive security** planning

### Documentation Quality
- ✅ **9,000+ words** of technical documentation
- ✅ **C4 architecture diagrams** and ERD
- ✅ **Detailed testing results** with video examples
- ✅ **Clear success criteria** and validation methodology

---

## 🔮 Future Enhancements

### Short Term
- [ ] Implement Flutter mobile app
- [ ] Build FastAPI backend
- [ ] Deploy MVP to cloud infrastructure
- [ ] Add more exercises (squats, deadlifts, bench press)

### Long Term
- [ ] Custom form-check builder for any exercise
- [ ] Social features (friends, groups, leaderboards)
- [ ] Premium subscription with server-side processing
- [ ] Integration with wearables and fitness trackers

---

## 📄 License

This project is available for educational and portfolio purposes. Please contact for commercial use.

---

## 👤 Author

- GitHub: [@rubeneck](https://github.com/rubeneck02)

---

## 🙏 Acknowledgments

- **MediaPipe** team for the excellent pose estimation framework
- **User testers**: Tayfun Korkmaz, Luuk Weiss, Timothy Sealy for valuable feedback
- **Teachers**: Timothy and Luuk for guidance on prototype presentation and documentation

---

## 📊 Project Stats

- **Documentation**: ~9,000 words across 3 comprehensive documents
- **Prototypes**: 4 working implementations
- **Test Videos**: 10+ scenarios
- **Technologies Evaluated**: 20+
- **Wireframe Iterations**: 3
- **User Tests**: 3

---

**⭐ If you find this project interesting, please consider starring the repository!**
