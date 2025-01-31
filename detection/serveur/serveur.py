from flask import Flask, request, jsonify
from flask_cors import CORS
import tensorflow as tf
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
import io
from ultralytics import YOLO
import base64
import torch

server = Flask(__name__)
CORS(server)

# MODELE
model = tf.keras.models.load_model("modele/modele_AVEC_SANS.h5")
yolo_model = YOLO('modele/yolo_model_trained.pt')  # Charge le modèle YOLO
yolo_model.eval()

# Taille de l'image attendue par le modèle
IMG_SIZE = (224, 224)

def preprocess_image(image):
    res_image = image.resize(IMG_SIZE)
    res_image = np.array(res_image) / 255.0
    res_image = np.expand_dims(res_image, axis=0)
    return res_image

def process_yolo_image(image):
    print("[DEBUG] Début du process YOLO")

    image_np = np.array(image)
    image_resized = cv2.resize(image_np, (640, 640))
    image_resized = cv2.cvtColor(image_resized, cv2.COLOR_RGB2BGR)

    image_tensor = torch.from_numpy(image_resized).float() / 255.0
    image_tensor = image_tensor.permute(2, 0, 1).unsqueeze(0)

    with torch.no_grad():
        results = yolo_model.predict(image_tensor)

    print("[DEBUG] YOLO terminé")
    return results

@server.route('/', methods=['GET'])
def home():
    return jsonify({"message": "Le serveur fonctionne 🚀"})

@server.route("/predict", methods=["POST"])
def predict():
    try:
        file = request.files["file"]
        image = Image.open(io.BytesIO(file.read())).convert("RGB")
        print("[DEBUG] Image reçue et convertie")

        image_for_keras = preprocess_image(image)
        prediction = model.predict(image_for_keras)
        result = "Défectueux" if prediction[0][0] < 0.5 else "Non Défectueux"

        print(f"[DEBUG] Prédiction Keras : {result}")

        if result == "Défectueux":
            print("[DEBUG] Détection YOLO en cours...")

            yolo_results = process_yolo_image(image)

            boxes = yolo_results[0].boxes.xywh.cpu().numpy()
            confidences = yolo_results[0].boxes.conf.cpu().numpy()
            class_ids = yolo_results[0].boxes.cls.cpu().numpy()
            names = yolo_results[0].names

            orig_width, orig_height = image.size
            yolo_width, yolo_height = 640, 640

            boxes[:, 0] *= orig_width / yolo_width
            boxes[:, 1] *= orig_height / yolo_height
            boxes[:, 2] *= orig_width / yolo_width
            boxes[:, 3] *= orig_height / yolo_height

            print("[DEBUG] Ajustement des boîtes terminé")

            image_with_boxes = image.copy()
            draw = ImageDraw.Draw(image_with_boxes)

            try:
                font = ImageFont.truetype("arial.ttf", 20)  # Police système (ajuster la taille si nécessaire)
            except:
                font = ImageFont.load_default()  # Si "arial.ttf" n'est pas dispo, utiliser la police par défaut

            for box, confidence, class_id in zip(boxes, confidences, class_ids):
                if confidence > 0.5:
                    x, y, w, h = box
                    class_name = names[int(class_id)]

                    left = x - w / 2
                    top = y - h / 2
                    right = x + w / 2
                    bottom = y + h / 2

                    draw.rectangle([left, top, right, bottom], outline="red", width=3)

                    label = f"{class_name} {confidence:.2f}"

                    text_bbox = draw.textbbox((0, 0), label, font=font)
                    text_width = text_bbox[2] - text_bbox[0]
                    text_height = text_bbox[3] - text_bbox[1]
                    text_x = left
                    text_y = top - text_height - 5  # Placer le texte au-dessus de la boîte

                    # Dessiner un fond semi-transparent derrière le texte
                    draw.rectangle(
                        [text_x, text_y, text_x + text_width + 4, text_y + text_height + 4],
                        fill=(0, 0, 0, 180)  # Fond noir semi-transparent
                    )

                    draw.text((text_x + 2, text_y + 2), label, fill="white", font=font)

            print("[DEBUG] Dessin des boîtes terminé")

            img_byte_arr = io.BytesIO()
            image_with_boxes.save(img_byte_arr, format='PNG')
            img_data = base64.b64encode(img_byte_arr.getvalue()).decode('utf-8')

            return jsonify({
                "prediction": result,
                "yolo_image": img_data
            })

        return jsonify({"prediction": result})

    except Exception as e:
        print(f"[ERREUR] {str(e)}")
        return jsonify({"error": str(e)}), 500

@server.route("/predict-test", methods=["GET"])
def predict_test():
    try:
        img_path = 'image_114_SL.png'
        image = cv2.imread(img_path)
        image = cv2.resize(image, IMG_SIZE)
        image = image / 255.0
        image = np.expand_dims(image, axis=0)

        predictions = model.predict(image)

        print("[DEBUG] Prédiction de test : ", predictions)
        return jsonify({"message": "Route de test GET fonctionnelle."})

    except Exception as e:
        print(f"[ERREUR] {str(e)}")
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    server.run(host='0.0.0.0', port=8000, debug=True)
