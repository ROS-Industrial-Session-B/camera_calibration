## TF base_link to camera_link camera near ATC
```sh
ros2 run tf2_ros static_transform_publisher \
  --x -0.570655 --y -0.302514 --z 1.097543 \
  --qx -0.347795 --qy 0.369624 --qz 0.587607 --qw 0.630186 \
  --frame-id base_link \
  --child-frame-id camera_link
```
## TF base_link to camera_link other fixed camera
```sh
ros2 run tf2_ros static_transform_publisher \
  --x -0.146632 --y 0.922588 --z 0.668146 \
  --qx 0.145830 --qy 0.173880 --qz -0.680934 --qw 0.696296 \
  --frame-id base_link \
  --child-frame-id camera_link
```
## TF wrist_3_link to camera_link camera fixed on wrist_3_link
```sh
ros2 run tf2_ros static_transform_publisher \
  --x 0.027296 --y 0.055951 --z 0.024716 \
  --qx 0.269893 --qy -0.652170 --qz 0.275625 --qw 0.652582 \
  --frame-id wrist_3_link \
  --child-frame-id camera_link
```