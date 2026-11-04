import sys
from typing import Dict, Tuple
import numpy as np
from scipy.spatial.transform import Rotation as R
import yaml

# Constant transformation matrix: camera_color_optical_frame -> camera_bottom_screw_frame
T_OPTICAL_TO_SCREW: np.ndarray = np.array([
    [0.000, -1.000,  0.000,  0.033],
    [0.000,  0.000, -1.000,  0.012],
    [1.000,  0.000,  0.000, -0.011],
    [0.000,  0.000,  0.000,  1.000]
])


def load_calibration_data(yaml_path: str) -> Dict[str, float]:
    """Reads the calibration YAML file and extracts camera mount parameters.

    Args:
        yaml_path: The file path to the input calibration YAML.

    Returns:
        A dictionary containing the x, y, z translation and qx, qy, qz, qw quaternion.

    Raises:
        ValueError: If 'camera_mount_to_camera' key is missing from the file.
    """
    with open(yaml_path, 'r') as f:
        data = yaml.safe_load(f)
        
    if 'camera_mount_to_camera' not in data:
        raise ValueError("The key 'camera_mount_to_camera' is missing from the calibration file.")
        
    return data['camera_mount_to_camera']


def compute_final_transform(calib: Dict[str, float]) -> Tuple[np.ndarray, np.ndarray]:
    """Computes the final translation and RPY orientation from parent to screw link.

    Args:
        calib: Dictionary containing 'x', 'y', 'z', 'qx', 'qy', 'qz', 'qw'.

    Returns:
        A tuple containing:
            - final_t: A numpy array of shape (3,) for XYZ translation.
            - final_rpy: A numpy array of shape (3,) for Roll-Pitch-Yaw rotation.
    """
    t1 = np.array([calib['x'], calib['y'], calib['z']])
    q1 = np.array([calib['qx'], calib['qy'], calib['qz'], calib['qw']])
    
    # Reconstruct the 4x4 transformation matrix: parent_link -> camera_color_optical_frame
    T_parent_to_optical = np.eye(4)
    T_parent_to_optical[:3, :3] = R.from_quat(q1).as_matrix()
    T_parent_to_optical[:3, 3] = t1
    
    # Chain transformations: parent_link -> camera_bottom_screw_frame
    T_parent_to_screw = np.dot(T_parent_to_optical, T_OPTICAL_TO_SCREW)
    
    final_t = T_parent_to_screw[:3, 3]
    final_rpy = R.from_matrix(T_parent_to_screw[:3, :3]).as_euler('xyz')
    
    return final_t, final_rpy


def write_output_yaml(
    camera_name: str, 
    parent_link: str, 
    translation: np.ndarray, 
    rpy: np.ndarray
) -> None:
    """Generates and writes the formatted transform result into a target YAML file.

    Args:
        camera_name: Name identifier for the camera (e.g., 'camera_2').
        parent_link: Target parent frame name (e.g., 'base_link').
        translation: NumPy array containing calculated [X, Y, Z].
        rpy: NumPy array containing calculated [Roll, Pitch, Yaw].
    """
    output_filename = f"tf_{parent_link}_to_{camera_name}_bottom_screw_frame.yaml"
    child_frame_name = f"{camera_name}_bottom_screw_frame"
    
    with open(output_filename, 'w') as f:
        f.write(f"{camera_name}:\n")
        f.write(f"  parent_link: {parent_link}\n")
        f.write(f"  child_link: {child_frame_name}\n")
        f.write(f"  xyz: [{translation[0]:.6f}, {translation[1]:.6f}, {translation[2]:.6f}]\n")
        f.write(f"  rpy: [{rpy[0]:.12f}, {rpy[1]:.12f}, {rpy[2]:.12f}]\n")
        
    print(f"Successfully generated static TF config: {output_filename}")


def main() -> None:
    """Execution entrypoint handling CLI wrapper logic."""
    if len(sys.argv) < 4:
        print("Usage: python3 calcul_tf.py <chemin_fichier_yaml> <nom_camera> <parent_link>")
        sys.exit(1)
        
    yaml_path: str = sys.argv[1]
    camera_name: str = sys.argv[2]
    parent_link: str = sys.argv[3]
    
    try:
        calib_data = load_calibration_data(yaml_path)
        translation, rpy = compute_final_transform(calib_data)
        write_output_yaml(camera_name, parent_link, translation, rpy)
    except Exception as e:
        print(f"Execution Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()