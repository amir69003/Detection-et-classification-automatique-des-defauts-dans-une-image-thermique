import cv2
import numpy as np
from PIL import Image, ImageDraw
import torch
import io
from ultralytics import YOLO
import base64

# Charger le modèle YOLO
yolo_model = YOLO('modele/yolo_model_trained.pt')  # Charge ton modèle YOLO local
yolo_model.eval()  # Mettre le modèle en mode évaluation

def process_yolo_image(image):
    # Convertir l'image en un format compatible pour YOLO
    image = np.array(image)

    # Redimensionner l'image à 640x640 (car YOLO s'attend à cette taille)
    image_resized = cv2.resize(image, (640, 640))

    # Convertir l'image en format BGR (YOLO attend ce format pour OpenCV)
    image_resized = cv2.cvtColor(image_resized, cv2.COLOR_RGB2BGR)

    # Convertir l'image en tensor PyTorch, et normaliser entre 0 et 1
    image_tensor = torch.from_numpy(image_resized).float() / 255.0

    # Réarranger la forme de l'image à (1, 3, 640, 640) => BCHW
    image_tensor = image_tensor.permute(2, 0, 1).unsqueeze(0)

    # Faire une prédiction avec YOLO
    with torch.no_grad():
        results = yolo_model.predict(image_tensor)  # Prédiction sur l'image

    return results


def annotate_yolo(image, results):
    # Accéder aux résultats YOLO
    boxes = results[0].boxes.xywh.cpu().numpy()  # Coordonnées des boîtes en xywh
    confidences = results[0].boxes.conf.cpu().numpy()  # Les scores de confiance
    class_ids = results[0].boxes.cls.cpu().numpy()  # Identifiants des classes détectées
    names = results[0].names  # Noms des classes

    # Convertir l'image en format PIL
    pil_image = Image.fromarray(image)

    # Dessiner les boîtes sur l'image
    draw = ImageDraw.Draw(pil_image)
    for box, confidence, class_id in zip(boxes, confidences, class_ids):
        if confidence > 0.5:  # Filtrer les détections avec un score de confiance élevé
            x, y, w, h = box
            class_name = names[int(class_id)]  # Récupérer le nom de la classe
            # Calculer les coordonnées du coin supérieur gauche et inférieur droit
            left = x - w / 2
            top = y - h / 2
            right = x + w / 2
            bottom = y + h / 2

            # Dessiner un rectangle autour de l'objet détecté
            draw.rectangle([left, top, right, bottom], outline="red", width=3)
            # Ajouter le texte avec le nom de la classe et la confiance
            draw.text((left, top), f"{class_name} {confidence:.2f}", fill="red")


        # Convertir l'image annotée en base64 pour l'envoyer au frontend
        img_byte_arr = io.BytesIO()
        pil_image.save(img_byte_arr, format='PNG')
        img_byte_arr = img_byte_arr.getvalue()
        img_data = base64.b64encode(img_byte_arr).decode('utf-8')

        print("Img data : ", img_data)

    return pil_image


# Charger une image à tester
image_path = 'image_114_SL.png'  # Remplace par le chemin de ton image
image = Image.open(image_path).convert("RGB")

# Processus YOLO
yolo_results = process_yolo_image(image)

# Annoter l'image avec les boîtes YOLO
yolo_annotated_image = annotate_yolo(np.array(image), yolo_results)

# Afficher l'image annotée
yolo_annotated_image.show()

# Sauvegarder l'image annotée si nécessaire
yolo_annotated_image.save('yolo_annotated_image.png')
