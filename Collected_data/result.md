## TF base_link to camera_link camera near ATC (camera_3)
Calibrated 2026-11-06, dataset `Eye-to-hand/Camera_near_ATC_2026-11-06`, final cost per obs 0.22 px
```sh
ros2 run tf2_ros static_transform_publisher \
  --x -0.568019 --y -0.300198 --z 1.099042 \
  --qx -0.311229 --qy 0.357457 --qz 0.581009 --qw 0.661656 \
  --frame-id base_link \
  --child-frame-id camera_link
```
<!-- previous (Camera_near_ATC/Data_1): x -0.570655 y -0.302514 z 1.097543 qx -0.347795 qy 0.369624 qz 0.587607 qw 0.630186 -->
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