## Config du nom et du mail de celui qui Push
```Bash
git config --global user.name "may-rm"
git config --global user.email "raphael.moussay@ipa.fraunhofer.de"
```

## io
```bash
ros2 service call /io_and_status_controller/set_io ur_msgs/srv/SetIO "{fun: 1, pin: 1, state: 0.0}"
```
## Lancer le driver

```bash
# working
ros2 launch ur_robot_driver ur_control.launch.py \
  ur_type:=ur5e \
  robot_ip:=192.168.1.10 \
  reverse_ip:=192.168.1.5 \
  launch_rviz:=true \
  launch_dashboard_client:=false
```


## UR control for scaled_jtc

```bash
ros2 control list_controllers

ros2 control switch_controllers --activate scaled_joint_trajectory_controller
```

Ref: https://control.ros.org/jazzy/doc/ros2_control/ros2controlcli/doc/userdoc.html

Disable check start first position:

```sh
cd /opt/ros/jazzy/share/ur_robot_driver/launch
gedit test_scaled_joint_trajectory_controller.launch.py
```

```python
from launch import LaunchDescription
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch.actions import DeclareLaunchArgument
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    position_goals = PathJoinSubstitution(
        [
            FindPackageShare("ur_robot_driver"),
            "config",
            "test_goal_publishers_config.yaml",
        ]
    )

    check_starting_point = LaunchConfiguration("check_starting_point")

    return LaunchDescription(
        [
            DeclareLaunchArgument(
                "check_starting_point",
                default_value="false",
                description="Verify that the robot is at a preconfigured pose in order to avoid large unexpected motions.",
            ),
            Node(
                package="ros2_controllers_test_nodes",
                executable="publisher_joint_trajectory_controller",
                name="publisher_scaled_joint_trajectory_controller",
                parameters=[
                    position_goals,
                    {
                        "check_starting_point": check_starting_point,
                    },
                ],
                output="screen",
            ),
        ]
    )
```

https://docs.universal-robots.com/Universal_Robots_ROS2_Documentation/doc/ur_robot_driver/ur_robot_driver/doc/usage/move.html

## Launch Scaled_JTC
```bash
ros2 launch ur_robot_driver test_scaled_joint_trajectory_controller.launch.py 
```

## Launch moveit

```sh
ros2 launch ur_moveit_config ur_moveit.launch.py ur_type:=ur5e launch_rviz:=true
```

## URDF de la camera

```bash
ros2 run robot_state_publisher robot_state_publisher \
  --ros-args \
  -p robot_description:="$(xacro /home/adm-may/ws/raphael_ws/src/realsense-ros/realsense2_description/urdf/test_d435_camera.urdf.xacro use_nominal_extrinsics:=true)" \
  -r /robot_description:=/camera_description
```

## Base_link to Camera_link

```bash
ros2 run tf2_ros static_transform_publisher \
  --x -0.146632 --y 0.922588 --z 0.668146 \
  --qx 0.145830 --qy 0.173880 --qz -0.680934 --qw 0.696296 \
  --frame-id base_link \
  --child-frame-id camera_link
```