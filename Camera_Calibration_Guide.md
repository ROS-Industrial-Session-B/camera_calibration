# Camera Extrinsic Calibration Guide (RealSense + industrial_calibration)

This guide describes an end-to-end workflow to perform **extrinsic calibration** using `industrial_calibration` with an Intel RealSense camera.

It supports two common setups:

- <span style="color:#0B5394"><strong>Eye-to-Hand</strong></span>: the camera is fixed in the workspace; the target moves with the robot.
- <span style="color:#38761D"><strong>Eye-in-Hand</strong></span>: the camera moves with the robot; the target is fixed in the workspace. <span style="color:red"><strong>Please note that eye-in-hand calibration is not as precise as eye-to-hand calibration.</strong></span>

---

## 1. Workspace Preparation

### 1.1 GitHub Repositories
Before you start, make sure these repositories are present in your workspace `src/`:

- https://github.com/realsenseai/realsense-ros
- https://github.com/ros-industrial/industrial_calibration
- https://github.com/ros-industrial/industrial_calibration_ros2

### 1.2 Dependencies and Build

```bash
cd <workspace>
vcs import src < src/camera_calibration/calibration_dependencies.repos
rosdep install --from-paths src -iry

# Build
colcon build --packages-up-to
```

## 2. Target Definition (ChArUco)

Generate the ChArUco board using the Python script `generate_charuco.py` or with this website https://calib.io/pages/camera-calibration-pattern-generator.

- Print at 1:1 scale if possible.
- Update the file `industrial_calibration_ros2/config/target_detector_config.yaml` with the correct dimensions of your printed target.



---

## 3. Launch the Hardware

Run each command in a separate terminal.

### 3.1 Robots Driver


<span style="color:purple"><strong>UR5e</strong></span>
```bash
ros2 launch ur_robot_driver ur_control.launch.py \
  ur_type:=ur5e \
  robot_ip:=192.168.1.10 \
  reverse_ip:=192.168.1.5 \
  launch_rviz:=false \
  launch_dashboard_client:=false
```

<span style="color:orange"><strong>Igus rebel</strong></span>
```bash
ros2 launch igus_rebel rebel.launch.py
```

### 3.2 Intel RealSense Camera Driver

```bash
ros2 launch realsense2_camera rs_launch.py \
  enable_color:=true \
  enable_depth:=true
```

If you have multiple cameras, launch the correct one using its serial number (read it on the label or run `rs-enumerate-devices | grep "Serial Number"`):

```bash
# Example: camera on the robot
ros2 launch realsense2_camera rs_launch.py \
  serial_no:="'236522071516'" \
  enable_color:=true \
  enable_depth:=true

# Example: fixed camera
# Camera near ATC
ros2 launch realsense2_camera rs_launch.py \
  serial_no:="'346122070507'" \
  enable_color:=true \
  enable_depth:=true

# Other fixed camera
ros2 launch realsense2_camera rs_launch.py \
  serial_no:="'419522073259'" \
  enable_color:=true \
  enable_depth:=true
```

---

## 4. Extrinsic Calibration (Eye-to-Hand / Eye-in-Hand)

### 4.0 Choose Your Setup (Read This First)

<span style="color:#0B5394"><strong>Eye-to-Hand</strong></span> (fixed camera, moving target)

- Camera TF guess: `base_link` → `camera_color_optical_frame`
- Target TF guess: `wrist_3_link` → `cal_target_frame`
- `static_camera: true`

<span style="color:#38761D"><strong>Eye-in-Hand</strong></span> (moving camera, fixed target)

- Camera TF guess: `wrist_3_link` → `camera_color_optical_frame`
- Target TF guess: `base_link` → `cal_target_frame`
- `static_camera: false`

---

### 4.1 data_collection.launch.xml Configuration

The launch file `data_collection.launch.xml` (package `industrial_calibration_ros2`) takes two "mount" frames:

- `camera_mount_frame`: the frame the **camera** is rigidly attached to.
- `target_mount_frame`: the frame the **ChArUco target** is rigidly attached to.

With `static_camera:=true` the data collector records `camera_mount_frame` → `target_mount_frame` for every observation; with `static_camera:=false` it records `target_mount_frame` → `camera_mount_frame`. In both cases this must be the robot pose (`base_link` → last link). If the two mount frames are swapped, every recorded pose is inverted and the calibration result is wrong.

| Argument | <span style="color:#0B5394"><strong>Eye-to-Hand</strong></span> | <span style="color:#38761D"><strong>Eye-in-Hand</strong></span> |
| --- | --- | --- |
| `static_camera` | `true` | `false` |
| `camera_mount_frame` | `base_link` | last robot link |
| `target_mount_frame` | last robot link | `base_link` |
| `camera_frame` | camera optical frame, e.g. `camera_3_color_optical_frame` | camera optical frame, e.g. `camera_2_color_optical_frame` |
| `image_topic` | e.g. `/camera/camera_3/color/image_raw` | e.g. `/camera/camera_2/color/image_raw` |

The last robot link is `wrist_3_link` for the <span style="color:purple"><strong>UR5e</strong></span> and `link6` for the <span style="color:orange"><strong>Igus rebel</strong></span>.

The default values in `data_collection.launch.xml` are set for **Eye-to-Hand with camera 3 on the UR5e**:

```xml
<arg name="target_mount_frame" default="wrist_3_link"/>
<arg name="target_frame" default="cal_target_frame"/>
<arg name="camera_mount_frame" default="base_link"/>
<arg name="camera_frame" default="camera_3_color_optical_frame"/>
<arg name="image_topic" default="/camera/camera_3/color/image_raw"/>
<arg name="static_camera" default="true"/>
```

For any other setup, override the arguments on the command line instead of editing the file (see 4.2).

Confirm that the image topic and optical frame match your RealSense driver (with `camera_name:=camera_3` the topics are under `/camera/camera_3/` and the frames are prefixed with `camera_3_`):

```bash
ros2 topic list | grep -E "image_raw|image_rect"
ros2 topic echo --once /camera/camera_3/color/camera_info
ros2 run tf2_ros tf2_echo camera_3_link camera_3_color_optical_frame
```

The `target_detector_config.yaml` used by the detector node should describe the same printed board as `target_finder` in `extrinsic_calibration.yaml` (4.6).

---

### 4.2 Launch Data Collection

```bash
source install/setup.bash
ros2 launch industrial_calibration_ros data_collection.launch.xml
```

The install space keeps its own copy of the launch file: after editing it, run `colcon build --packages-select industrial_calibration_ros` again.

To override the defaults without editing the file:

<span style="color:#0B5394"><strong>Eye-to-Hand</strong></span> (fixed camera 3, target on the UR5e)
```bash
ros2 launch industrial_calibration_ros data_collection.launch.xml \
  static_camera:=true \
  camera_mount_frame:=base_link \
  target_mount_frame:=wrist_3_link \
  camera_frame:=camera_3_color_optical_frame \
  image_topic:=/camera/camera_3/color/image_raw
```

<span style="color:#38761D"><strong>Eye-in-Hand</strong></span> (camera 2 on the UR5e, fixed target)
```bash
ros2 launch industrial_calibration_ros data_collection.launch.xml \
  static_camera:=false \
  camera_mount_frame:=wrist_3_link \
  target_mount_frame:=base_link \
  camera_frame:=camera_2_color_optical_frame \
  image_topic:=/camera/camera_2/color/image_raw
```
---

### 4.3 Collect Observations

Move the robot through different poses to capture images and TF data. Collect **10 to 20 observations** with varied positions and orientations.

#### Method A: RViz GUI (Recommended)

- After moving the robot to a new pose, click **“Calls the observation trigger service using ROS”**:

<p align="center">
  <img src="./Graphical_User_Interface_Screenshot/save_position.png" alt="Trigger observation" width="700" />
</p>

Tip: Utilize `gsconnect` to click the button from your phone (`kde connect` app).

- When the dataset is complete, click **“Save dataset”**:

<p align="center">
  <img src="./Graphical_User_Interface_Screenshot/save_button.png" alt="Save dataset" width="700" />
</p>

RViz will print the absolute output path (for example `/tmp/calibration/2026-05-21_14:22:11`).

#### Method B: Terminal (Headless)

- For each pose:

```bash
ros2 service call /trigger std_srvs/srv/Trigger {}
```

- When finished:

```bash
ros2 service call /save std_srvs/srv/Trigger {}
```

---

### 4.4 Publish Initial TF Guesses

Before running the Ceres optimization, publish approximate initial transforms (“guesses”) for **both** the camera and the target to verify if they are around the correct position.

> <span style="color:#B45F06"><strong>Important:</strong></span> the solver requires the **optical frame** (typically `camera_color_optical_frame`).
> If you use `camera_link`, you may get: <em>“Projected target feature lies behind the image plane”</em>.

#### <span style="color:#0B5394"><strong>Eye-to-Hand</strong></span> (fixed camera, target on robot)

**Terminal 4: target guess** (`wrist_3_link` → `cal_target_frame`)  
<span style="color:purple"><strong>UR5e</strong></span>
```bash
ros2 run tf2_ros static_transform_publisher \
  --x 0.05 --y -0.10 --z 0.01 \
  --qx 0.0 --qy 1.0 --qz 0.0 --qw 0.0 \
  --frame-id wrist_3_link \
  --child-frame-id cal_target_frame
```
<span style="color:orange"><strong>Igus rebel</strong></span>
```bash
ros2 run tf2_ros static_transform_publisher \
  --x 0.05 --y -0.10 --z 0.01 \
  --qx 0.0 --qy 1.0 --qz 0.0 --qw 0.0 \
  --frame-id link6 \
  --child-frame-id cal_target_frame
```

**Terminal 5: camera guess** (`base_link` → `camera_color_optical_frame`)  

<span style="color:purple"><strong>UR5e</strong></span>
```bash
ros2 run tf2_ros static_transform_publisher \
  --x -0.18 --y 0.9400 --z 0.680 \
  --qx 0.000 --qy 0.818 --qz -0.575 --qw 0.000 \
  --frame-id base_link \
  --child-frame-id camera_color_optical_frame
```
<span style="color:orange"><strong>Igus rebel</strong></span>
```bash
ros2 run tf2_ros static_transform_publisher \
  --x 0.8 --y -0.22 --z 0.40 \
  --qx -0.5 --qy -0.5 --qz 0.5 --qw 0.5 \
  --frame-id base_link \
  --child-frame-id camera_color_optical_frame
```


#### <span style="color:#38761D"><strong>Eye-in-Hand</strong></span> (camera on robot, fixed target)

**Terminal 4: target guess** (`base_link` → `cal_target_frame`)  
<span style="color:purple"><strong>UR5e</strong></span>
```bash
ros2 run tf2_ros static_transform_publisher \
  --x -0.79 --y -0.27 --z -0.01 \
  --qx 0.7071068 --qy 0.7071068 --qz 0 --qw 0 \
  --frame-id base_link \
  --child-frame-id cal_target_frame
```

**Terminal 5: camera guess** (`wrist_3_link` → `camera_color_optical_frame`)   
<span style="color:purple"><strong>UR5e</strong></span>
```bash
ros2 run tf2_ros static_transform_publisher \
  --x 0.04 --y 0.04 --z 0.0 \
  --qx 0.000 --qy 0.0 --qz -0.9238795 --qw -0.3826834 \
  --frame-id wrist_3_link \
  --child-frame-id camera_color_optical_frame
```

---

### 4.5 Verify TFs in RViz

Add a **TF** display in RViz and enable at least:

- `base_link`
- `camera_color_optical_frame`
- `cal_target_frame`

Expected behavior:

- <span style="color:#0B5394"><strong>Eye-to-Hand:</strong></span> the camera frame is fixed; the target frame moves with the robot.
- <span style="color:#38761D"><strong>Eye-in-Hand:</strong></span> the target frame is fixed; the camera frame moves with the robot.

Remember the optical frame convention: **Z forward**, **X right**, **Y down** or **X red**, **Y green**, **Z blue**.

<p align="center">
  <img src="./Graphical_User_Interface_Screenshot/realsense_urdf.png" alt="Optical frame convention (X right, Y down, Z forward)" width="520" />
</p>

---

### 4.6 Create the Extrinsic Calibration Configuration File

Create `extrinsic_calibration.yaml` with your intrinsics, target definition, and initial guesses.

Setup-dependent mapping (this is where most mistakes happen):

- <span style="color:#0B5394"><strong>Eye-to-Hand:</strong></span> `static_camera: true`, `camera_mount_to_camera_guess` is `base_link` → `camera_color_optical_frame`, `target_mount_to_target_guess` is `wrist_3_link` → `cal_target_frame`.
- <span style="color:#38761D"><strong>Eye-in-Hand:</strong></span> `static_camera: false`, `camera_mount_to_camera_guess` is `wrist_3_link` → `camera_color_optical_frame`, `target_mount_to_target_guess` is `base_link` → `cal_target_frame`.

```yaml
static_camera: true # true for Eye-to-Hand, false for Eye-in-Hand
homography_threshold: 2.0

# Get intrinsics from: ros2 topic echo /camera/color/camera_info
# K matrix is [fx, 0, cx; 0, fy, cy; 0, 0, 1]
intrinsics:
  fx: 605.9193115234375
  fy: 605.1989135742188
  cx: 318.06964111328125
  cy: 253.91415405273438

# Must match the ChArUco generation parameters (update if you printed at a different scale)
target_finder:
  type: CharucoGridTargetFinder
  rows: 10
  cols: 6
  chessboard_dim: 0.0275
  aruco_marker_dim: 0.0213
  dictionary: 2 # DICT_4X4_250  we can find the number in https://codebrowser.dev/opencv/opencv/modules/objdetect/include/opencv2/objdetect/aruco_dictionary.hpp.html

# Guess: (mount frame) -> camera_color_optical_frame
camera_mount_to_camera_guess:
  x: -0.305
  y: 1.300
  z: 0.680
  qx: 0.000
  qy: 0.818
  qz: -0.575
  qw: 0.000

# Guess: (mount frame) -> cal_target_frame
target_mount_to_target_guess:
  x: 0.05
  y: -0.10
  z: 0.01
  qx: 0.0
  qy: 1.0
  qz: 0.0
  qw: 0.0
```

---

### 4.7 Run the Calibration (RViz)

1. Click **“Load observations file…”** and select your saved `cal_data.yaml`.

<p align="center">
  <img src="./Graphical_User_Interface_Screenshot/load_observations_file_button.png" alt="Load observations file" width="700" />
</p>

2. Click **“Load extrinsic calibration configuration file…”** and select `extrinsic_calibration.yaml`.

<p align="center">
  <img src="./Graphical_User_Interface_Screenshot/load_data_file_button.png" alt="Load extrinsic configuration" width="700" />
</p>

3. Validate observations: click rows in the **Observations** tab and confirm the detected ChArUco points look correct.
4. Click **“Run calibration”** (green play button).

<p align="center">
  <img src="./Graphical_User_Interface_Screenshot/calculate_button.png" alt="Run calibration" width="700" />
</p>

5. Click **“Save calibration results”** and update your project TF/URDF with the calibrated values.

<p align="center">
  <img src="./Graphical_User_Interface_Screenshot/save_calibration_button.png" alt="Save calibration results" width="700" />
</p>

6. Data will be save in the tmp directory with a timestamp, for example: `/tmp/calibration/2026-05-21_14:22:11/extrinsic_calibration_result.yaml`.

7. If you want to see if your calibration precise you can look the final cost per obs in the yaml.

The final cost per obs (final cost per observation) represents the average error, measured in pixels, between the actual position of the target on your images and the position predicted by the algorithm after computation.

(In plain terms: the closer this number is to 0, the more geometrically perfect your calibration is; a value of 0.1 is excellent, whereas a value of 5 means the algorithm's prediction is "off the mark" by an average of 5 pixels).