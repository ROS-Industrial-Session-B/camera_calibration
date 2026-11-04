import cv2

# 1. Définition des paramètres de votre fichier YAML
rows = 15
cols = 10
dictionary = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_250)

# Définition des tailles en pixels pour l'image (Haute résolution)
# Carré de 40mm = 400 pixels. Marqueur de 31mm = 310 pixels.
square_length_px = 400
marker_length_px = 310

# 2. Création de la cible ChArUco (Syntaxe spécifique à OpenCV 4.6)
board = cv2.aruco.CharucoBoard_create(cols, rows, float(square_length_px), float(marker_length_px), dictionary)

# Calcul de la taille totale de l'image (avec une petite marge blanche)
margin = 100
image_width = cols * square_length_px + (2 * margin)
image_height = rows * square_length_px + (2 * margin)

# 3. Génération de l'image (Syntaxe .draw() spécifique à OpenCV 4.6)
charuco_img = board.draw((image_width, image_height), marginSize=margin)

# 4. Sauvegarde
output_filename = "cible_charuco_15x10.png"
cv2.imwrite(output_filename, charuco_img)
print(f"Cible générée avec succès sous le nom : {output_filename}")