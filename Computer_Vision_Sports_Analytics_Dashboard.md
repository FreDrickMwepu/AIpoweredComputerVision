# Computer Vision Sports Analytics Dashboard

## Overview

This document describes the features visible in the provided sports
analytics interface and includes a detailed prompt for recreating a
similar dashboard.

## Features

### 1. Live Camera Feed

-   Real-time video captured from behind the athlete.
-   Wide-angle view aligned with the goal.
-   AI overlays rendered directly on the video.

### 2. Human Pose Estimation

-   Full-body skeleton with joints:
    -   Head
    -   Shoulders
    -   Elbows
    -   Wrists
    -   Hips
    -   Knees
    -   Ankles
    -   Feet
-   Used to analyze posture, balance, shooting mechanics, and
    biomechanics.

### 3. Player Tracking

-   Unique player identifier above the athlete.
-   Red downward tracking marker.
-   Persistent ID for multi-player tracking.

### 4. Goal Detection

-   Goal frame highlighted using a green outline.
-   Used for goal-line detection and shot evaluation.

### 5. Ball Detection & Tracking

-   Ball center detection.
-   Pixel coordinate estimation.
-   Trajectory prediction.
-   Speed estimation.

### 6. Shot Speed Panel

Displays: - Shot Speed (large) - Current Speed - Ball Pixel Coordinates

### 7. Distance to Goal

Displays: - Remaining distance to goal line - 3D coordinates (X, Y, Z)

### 8. Goal Prediction

Displays: - GOAL / NO GOAL prediction - Goal-line detector status

### 9. Pose-at-Contact Visualization

Small inset showing: - Contact pose - Skeleton snapshot - Foot position

### 10. Joint Angle Analysis

Example metrics: \| Joint \| Left \| Right \|
\|-------\|-----:\|------:\| \| Shoulder → Hip \| 12° \| -5° \| \| Hip →
Knee \| 43° \| 43° \| \| Knee → Ankle \| 37° \| 42° \|

### 11. Frame Information

Displays: - Current frame - Total frames - Playback progress

------------------------------------------------------------------------

# Suggested Technology Stack

-   OpenCV
-   YOLOv11 Detection
-   YOLO Pose
-   MediaPipe Pose
-   ByteTrack / DeepSORT
-   Kalman Filter
-   Perspective Transformation
-   NumPy
-   PyTorch
-   PyQt6 or Electron
-   CUDA acceleration (optional)

------------------------------------------------------------------------

# Dashboard Layout

``` text
---------------------------------------------------------------
|                      LIVE CAMERA                            |
|                                                             |
|  Player Pose Skeleton                                       |
|                                                             |
|             Goal Outline                                   |
|                                                             |
|-------------------------------------------------------------|
| Pose Contact View | Joint Angle Table                       |
---------------------------------------------------------------

---------------------------------------------------------------
| SHOT SPEED                                                  |
| 45 KM/H                                                     |
| Current Speed                                               |
| Ball Pixel Coordinates                                      |
|-------------------------------------------------------------|
| BALL DISTANCE TO GOAL                                       |
| 5.8 M                                                       |
| X Y Z Coordinates                                           |
|-------------------------------------------------------------|
| GOAL PREDICTION                                             |
| GOAL / NO                                                   |
| Goal Line Detector Status                                   |
---------------------------------------------------------------
```

# AI Prompt

Design a modern AI-powered computer vision sports analytics dashboard
for soccer shooting analysis. The interface should be divided vertically
into two sections.

The left section should display a live camera feed captured from behind
the player facing the goal. Overlay a real-time human pose estimation
skeleton with connected joints including the shoulders, elbows, wrists,
hips, knees, ankles, and feet. Display a player tracking ID above the
athlete with a red downward indicator. Highlight the goal using a bright
green outline. Include optional ball detection, trajectory
visualization, and tracking markers.

At the bottom of the video feed, include two compact analysis panels.
One should display a miniature pose-at-contact visualization, while the
other should contain a biomechanical joint angle table showing
measurements for the left and right sides.

The right section should contain stacked analytics cards with a clean
white background and orange headings.

The analytics cards should include: - Shot Speed with a large bold speed
value in KM/H. - Current Speed. - Ball Pixel Coordinates. - Ball
Distance to Goal Line. - Estimated 3D Ball Coordinates (X, Y, Z). - Goal
Prediction with a large YES/NO indicator. - Goal Line Detector Status. -
Current Frame Number.

The visual style should resemble professional sports analytics systems
such as Hawk-Eye, TRACAB, Stats Perform, or Second Spectrum. Use
minimalist typography, subtle borders, orange accent colors, and a clean
engineering-inspired layout. The dashboard should communicate real-time
AI processing capable of player tracking, pose estimation, ball
tracking, trajectory prediction, speed estimation, biomechanical
analysis, and goal prediction.
