import cv2
import numpy as np
import os
import glob

# ---- AJUSTEMENT DE LA PREMIÈRE CAPTURE D'ÉCRAN ----
# On adapte aux coins internes de votre damier (9x6 carrés -> 8x5 coins)
NUM_ROWS = 6
NUM_COLS = 9
# La taille réelle de vos carrés en mètres (26mm)
CB_BOARD_FIXED_SIDE_LENGTH = 0.026 

# On définit CHECKERBOARD pour la fonction findChessboardCorners plus bas
CHECKERBOARD = (NUM_ROWS, NUM_COLS)

objp = np.zeros((NUM_ROWS*NUM_COLS,3), np.float32)
objp[:,:2] = np.mgrid[0:NUM_ROWS,0:NUM_COLS].T.reshape(-1,2)
objp = objp * CB_BOARD_FIXED_SIDE_LENGTH

# ---- AJUSTEMENT DE LA DEUXIÈME CAPTURE D'ÉCRAN ----
objpoints = []
imgpoints = []

criteria = (cv2.TERM_CRITERIA_MAX_ITER + cv2.TERM_CRITERIA_EPS, 30, 0.001)

# Corrigé pour pointer vers votre dossier de Jpeg
images = glob.glob('./data-chessboard/*.jpg')

for fname in images:
    img = cv2.imread(fname)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # Trouver les coins
    ret, corners = cv2.findChessboardCorners(gray, CHECKERBOARD, cv2.CALIB_CB_ADAPTIVE_THRESH + cv2.CALIB_CB_FAST_CHECK + cv2.CALIB_CB_NORMALIZE_IMAGE)
    
    if ret == True:
        objpoints.append(objp)
        
        # Affiner les coordonnées
        corners2 = cv2.cornerSubPix(gray, corners, (11,11), (-1,-1), criteria)
        imgpoints.append(corners2)
        print(f"Damier détecté dans : {fname}")

# Calcul final
if len(imgpoints) > 0:
    ret, mtx, dist, rvecs, tvecs = cv2.calibrateCamera(objpoints, imgpoints, gray.shape[::-1], None, None)
    
    print('Camera Matrix:\n', mtx)
    print('Distortion coefficients:\n', dist)
else:
    print("Aucun damier détecté. Vérifiez vos images.")

    # Charger une de vos images de test
img_test = cv2.imread('data-chessboard/chessboard-01.jpg')

# Appliquer la correction de distorsion avec vos paramètres mtx et dist
img_corrigee = cv2.undistort(img_test, mtx, dist, None, mtx)

# Sauvegarder le résultat
cv2.imwrite('chessboard_corrige.jpg', img_corrigee)
print("Image de test corrigée enregistrée sous 'chessboard_corrige.jpg'")