import os
import sys
from typing import Dict, List, Any
import matplotlib.pyplot as plt
import numpy as np
from scipy.spatial.transform import Rotation as R
import yaml

# --- CONSTANTS ---
METER_TO_MM: float = 1000.0
PLOT_BOX_WIDTH: float = 0.5


def load_calibration_raw_data(file_mapping: Dict[str, str]) -> Dict[str, Dict[str, List[float]]]:
    """Parses YAML calibration files and extracts raw X, Y, Z and R, P, Y components.

    Extracts 'camera_mount_to_camera' values, converting positions to millimeters
    and orientations to Euler angles (Roll, Pitch, Yaw) in degrees.

    Args:
        file_mapping: A dictionary mapping calibration labels to file paths.

    Returns:
        A dictionary structured as:
        {
            'Calib_Name': {
                'pos': [x_mm, y_mm, z_mm],
                'rpy': [roll_deg, pitch_deg, yaw_deg]
            }
        }
    """
    extracted_data: Dict[str, Dict[str, List[float]]] = {}

    for label, filepath in file_mapping.items():
        if not os.path.exists(filepath):
            print(f"⚠️ Error: File '{filepath}' not found. Skipping {label}.")
            continue
            
        with open(filepath, 'r') as file:
            content: Dict[str, Any] = yaml.safe_load(file)
            
        camera_data: Dict[str, float] = content['camera_mount_to_camera']
        
        # Extraction de la position brute en mm
        pos_mm: List[float] = [
            camera_data['x'] * METER_TO_MM,
            camera_data['y'] * METER_TO_MM,
            camera_data['z'] * METER_TO_MM
        ]
        
        # Extraction et conversion du quaternion brute en RPY (degrés)
        quat: List[float] = [camera_data['qx'], camera_data['qy'], camera_data['qz'], camera_data['qw']]
        rpy_deg: List[float] = R.from_quat(quat).as_euler('xyz', degrees=True).tolist()
        
        extracted_data[label] = {
            'pos': pos_mm,
            'rpy': rpy_deg
        }
        
    return extracted_data


def plot_raw_components_boxplots(labels: List[str], raw_positions: np.ndarray, raw_rotations: np.ndarray) -> None:
    """Generates a 2x3 grid of boxplots comparing raw X,Y,Z (mm) and Roll,Pitch,Yaw (deg).

    Args:
        labels: String identifiers for annotating individual scatter points.
        raw_positions: NumPy array of shape (N, 3) holding X, Y, Z values.
        raw_rotations: NumPy array of shape (N, 3) holding Roll, Pitch, Yaw values.
    """
    # Création d'une grille de 2 lignes et 3 colonnes
    fig, axes = plt.subplots(2, 3, figsize=(16, 10))
    fig.suptitle("Raw Extrinsics Comparison Axe by Axe (Hand-in-Eye)", fontsize=16, fontweight='bold')

    axis_names: List[str] = ['X', 'Y', 'Z']
    rpy_names: List[str] = ['Roll (Rx)', 'Pitch (Ry)', 'Yaw (Rz)']

    # --- LIGNE 1 : POSITIONS BRUTES (X, Y, Z) ---
    for i in range(3):
        ax: plt.Axes = axes[0, i]
        data_slice: np.ndarray = raw_positions[:, i]
        
        ax.boxplot(data_slice, patch_artist=True, widths=PLOT_BOX_WIDTH,
                   boxprops=dict(facecolor='#d1e7dd', color='#0f5132'),
                   medianprops=dict(color='#0f5132', linewidth=2))
        ax.set_xticklabels([f'Axis {axis_names[i]}'])
        ax.set_ylabel('Raw Position (mm)', fontsize=11)
        ax.set_title(f'Dispersion Brute {axis_names[i]}', fontsize=12, fontweight='bold')
        ax.grid(axis='y', linestyle='--', alpha=0.7)
        
        # Superposition des points réels pour identifier les calibrations
        ax.scatter(np.ones_like(data_slice), data_slice, color='#198754', alpha=0.6, zorder=3)
        for idx, label in enumerate(labels):
            ax.annotate(f" {label} ({data_slice[idx]:.2f})", (1.05, data_slice[idx]), fontsize=8, alpha=0.8)

    # --- LIGNE 2 : ROTATIONS BRUTES (ROLL, PITCH, YAW) ---
    for i in range(3):
        ax: plt.Axes = axes[1, i]
        data_slice: np.ndarray = raw_rotations[:, i]
        
        ax.boxplot(data_slice, patch_artist=True, widths=PLOT_BOX_WIDTH,
                   boxprops=dict(facecolor='#cfe2ff', color='#084298'),
                   medianprops=dict(color='#084298', linewidth=2))
        ax.set_xticklabels([rpy_names[i]])
        ax.set_ylabel('Raw Orientation (Degrees °)', fontsize=11)
        ax.set_title(f'Dispersion Brute {rpy_names[i]}', fontsize=12, fontweight='bold')
        ax.grid(axis='y', linestyle='--', alpha=0.7)
        
        # Superposition des points réels pour identifier les calibrations
        ax.scatter(np.ones_like(data_slice), data_slice, color='#0d6efd', alpha=0.6, zorder=3)
        for idx, label in enumerate(labels):
            ax.annotate(f" {label} ({data_slice[idx]:.2f}°)", (1.05, data_slice[idx]), fontsize=8, alpha=0.8)

    plt.tight_layout(rect=[0, 0, 1, 0.95])
    print("\n🖥️ Rendering absolute boxplots... Close window to exit script.")
    plt.show()


def main() -> None:
    """Main orchestrator pipeline."""
    # 1. Define calibration files mapping
    fichiers_calibration: Dict[str, str] = {
        'Calib_1': 'tf_after_calibration_1',
        'Calib_2': 'tf_after_calibration_2',
        'Calib_3': 'tf_after_calibration_3',
        'Calib_4': 'tf_after_calibration_4',
        'Calib_5': 'tf_after_calibration_5',
        'Calib_6': 'tf_after_calibration_6',
        'final_TF_1': 'final_TF_1.yaml',
        'final_TF_2': 'final_TF_2.yaml',
        'final_TF_3': 'final_TF_3.yaml',
        'final_TF_4': 'final_TF_4.yaml',
        'final_TF_5': 'final_TF_5.yaml',
        'final_TF_6': 'final_TF_6.yaml',
        'Calib_2345': 'tf_after_calibration_2345'
    }

    # 2. Extract Data
    raw_data: Dict[str, Dict[str, List[float]]] = load_calibration_raw_data(fichiers_calibration)
    if not raw_data:
        print("❌ Error: No data could be loaded. Terminating.", file=sys.stderr)
        return

    # 3. Format into numpy structures for slicing
    labels: List[str] = list(raw_data.keys())
    raw_positions: np.ndarray = np.array([raw_data[name]['pos'] for name in labels])
    raw_rotations: np.ndarray = np.array([raw_data[name]['rpy'] for name in labels])

    # 4. Render directly the raw comparison
    plot_raw_components_boxplots(labels, raw_positions, raw_rotations)


if __name__ == '__main__':
    main()