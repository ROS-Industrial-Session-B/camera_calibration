# RealSense Hand-Eye Calibration

This repository collects notes and starting material for hand-eye calibration with an Intel RealSense camera and a robot arm.

Hand-eye calibration estimates the fixed transform between the camera and the robot. This transform is needed when camera detections, depth points, object poses, and robot poses must be used in the same TF tree.

## Calibration Cases

- **Eye-in-hand**: the RealSense camera is mounted on the robot wrist or end effector.
- **Eye-to-hand**: the RealSense camera is fixed in the workspace and observes the robot.

## Typical Setup

- Intel RealSense camera, for example D435, D435i, D455, or D405.
- Robot arm with a working ROS 2 driver and TF tree.
- Calibration target, for example ArUco, AprilTag, ChArUco, or checkerboard.
- ROS 2 RealSense wrapper.
- Target detector.
- Hand-eye calibration package.

## Important Frames

Common robot frames:

- `base_link`
- `tool0`
- `ee_link`

Common RealSense frames:

- `camera_link`
- `camera_color_frame`
- `camera_color_optical_frame`
- `camera_depth_optical_frame`

Use the optical frame, usually `camera_color_optical_frame`, when the target is detected in the RGB image.

## Basic Workflow

1. Start the robot driver.
2. Start the RealSense camera.
3. Start the calibration target detector.
4. Move the robot through several different poses.
5. Capture calibration samples.
6. Compute the hand-eye transform.
7. Publish the result as a static TF.
8. Validate the result in RViz.


## Calibration process

Follow steps in [camera_calibration_guide](Camera_Calibration_Guide.md).



## First Steps

For repositories and packages to investigate first, see [first_steps.md](first_steps.md).
