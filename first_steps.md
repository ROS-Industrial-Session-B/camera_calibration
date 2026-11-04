# First Steps for Hand-Eye Calibration

The goal is not to install everything immediately. First understand what each repository does and how it fits into the calibration pipeline.

## 1. Understand the Camera Driver

Start here:

- [realsenseai/realsense-ros](https://github.com/realsenseai/realsense-ros)

This is the ROS 2 wrapper for Intel RealSense cameras. It publishes the camera images, camera info, depth data, point clouds, and TF frames.

Things to check:

- How to launch the camera.
- Which image topic is used for RGB detection.
- Which `camera_info` topic belongs to that image.
- Which optical frame is used, usually `camera_color_optical_frame`.

Useful command:

```bash
ros2 launch realsense2_camera rs_launch.py enable_color:=true enable_depth:=true
```

Utilize Rviz to visualize the camera frame.

## 2. Look at the ROS-Industrial Calibration Stack

Main repositories:

- [ros-industrial/industrial_calibration](https://github.com/ros-industrial/industrial_calibration)
- [ros-industrial/industrial_calibration_ros2](https://github.com/ros-industrial/industrial_calibration_ros2)
- [ROS-Industrial calibration documentation](https://ros-industrial.github.io/industrial_calibration/)

These are important because ROS-Industrial provides a more complete calibration framework for industrial robot and camera systems.

Things to check:

- The extrinsic hand-eye calibration documentation.
- What input data the calibration tool expects.
- How observations are collected.
- How the output transform is represented.
- Whether the ROS 2 utility repository fits the local ROS 2 version.

## 3. Choose a Target Detector

A hand-eye calibration package needs to know where the calibration target is relative to the camera.

Possible detector repositories:

- [namo-robotics/aruco_markers](https://github.com/namo-robotics/aruco_markers)
- [christianrauch/apriltag_ros](https://github.com/christianrauch/apriltag_ros)

Use ArUco or AprilTag if the setup uses a printed marker. Use the ROS-Industrial target finder or a board target if the calibration workflow expects that format.

Things to check:

- Marker size in meters.
- Marker dictionary or tag family.
- Input image topic.
- Input camera info topic.
- Output pose topic or TF frame.

## 4. Compare With Lightweight Hand-Eye Packages

These packages are useful for learning and comparison:

- [marcoesposito1988/easy_handeye2](https://github.com/marcoesposito1988/easy_handeye2)
- [giuschio/ros2_handeye_calibration](https://github.com/giuschio/ros2_handeye_calibration)

They can help explain the basic hand-eye calibration flow:

- robot pose from TF
- target pose from camera detection
- sample collection
- transform solving
- static transform publishing

They may be easier to understand at first, even if ROS-Industrial is used later for the final workflow.

## 5. Check the Robot Driver

The calibration needs reliable robot TF data.

For a Universal Robots arm, look at:

- [UniversalRobots/Universal_Robots_ROS2_Driver](https://github.com/UniversalRobots/Universal_Robots_ROS2_Driver)

For another robot, use the matching ROS 2 driver.

Things to check:

- Is `base_link` published?
- Is `tool0` or the end-effector frame published?
- Is the robot state stable when a calibration sample is captured?
- Is the tool center point configured correctly?

## 6. Verify the TF Tree

Before running calibration, make sure the TF tree makes sense.

Useful commands:

```bash
ros2 run tf2_tools view_frames
ros2 run tf2_ros tf2_echo base_link tool0
ros2 run tf2_ros tf2_echo camera_color_optical_frame calibration_target
```

Expected result:

- The robot publishes `base_link -> tool0` or equivalent.
- The camera detector publishes `camera_color_optical_frame -> calibration_target` or equivalent.
- Frames are stable when the robot and target are not moving.

## 7. Recommended Reading Order

1. Read the RealSense ROS wrapper README.
2. Read the ROS-Industrial calibration getting started page.
3. Read the ROS-Industrial extrinsic hand-eye calibration page.
4. Test one target detector with the RealSense image topic.
5. Inspect `easy_handeye2` or `ros2_handeye_calibration` to understand the simple sample-based workflow.
6. Decide which calibration package to use for the actual experiment.

## 8. First Experiment Checklist

- RealSense camera launches successfully.
- RGB image topic is visible.
- Camera info topic is visible.
- Robot TF tree is visible.
- Calibration target is detected.
- Target pose is stable in RViz.
- At least 10-20 diverse robot poses can be captured.
- Calibration result is validated by publishing a static transform.
