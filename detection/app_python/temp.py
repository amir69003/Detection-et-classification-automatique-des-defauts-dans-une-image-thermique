import sys
import sqlite3
import base64
from PyQt6.QtWidgets import (
    QApplication, QWidget, QPushButton, QLabel, QVBoxLayout, QFileDialog,
    QStackedWidget, QListWidget, QListWidgetItem, QHBoxLayout, QMessageBox
)
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import Qt
import tensorflow as tf
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
from ultralytics import YOLO
import torch
import io
from os.path import basename  # Ajoute cette importation en haut du fichier
import threading
import cv2

# Chargement des modèles
model = tf.keras.models.load_model("../serveur/modele/modele_AVEC_SANS.h5")
yolo_model = YOLO('../serveur/modele/yolo_model_trained.pt')  # Charge YOLO
yolo_model.eval()

IMG_SIZE = (224, 224)

# Base de données SQLite
conn = sqlite3.connect("historique.db")
cursor = conn.cursor()
cursor.execute("""
    CREATE TABLE IF NOT EXISTS analyses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        image_name TEXT,
        result TEXT
    )
""")
conn.commit()
conn.close()

class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Analyse de Soudure")
        self.setGeometry(100, 100, 800, 600)

        # Style pour le mode sombre
        self.setStyleSheet("""
            QWidget {
                background-color: #2E2E2E;  /* Fond sombre */
                color: #FFFFFF;  /* Texte blanc */
            }

            QPushButton {
                background-color: #444444;  /* Fond des boutons */
                color: #FFFFFF;  /* Texte des boutons */
                border-radius: 5px;
                padding: 10px;
            }

            QPushButton:hover {
                background-color: #666666;  /* Fond des boutons au survol */
            }

            QLabel {
                color: #FFFFFF;  /* Texte des labels en blanc */
            }

            QListWidget {
                background-color: #333333;  /* Fond de la liste */
                color: #FFFFFF;  /* Texte en blanc */
                border: 1px solid #444444;  /* Bordure de la liste */
            }

            QListWidget::item {
                padding: 10px;
            }

            QListWidget::item:selected {
                background-color: #555555;  /* Fond de l'élément sélectionné */
            }

            QLineEdit {
                background-color: #444444;  /* Fond des champs de texte */
                color: #FFFFFF;  /* Texte des champs de texte */
                border-radius: 5px;
                padding: 5px;
            }

            QStackedWidget {
                background-color: #2E2E2E;  /* Fond de la pile de pages */
            }

            QScrollBar {
                background-color: #333333;
                color: #888888;
            }

            QScrollBar::handle {
                background-color: #666666;
            }
        """)

        # Layout principal
        main_layout = QHBoxLayout(self)

        # Sidebar
        self.sidebar = QListWidget()
        self.sidebar.addItem(QListWidgetItem("Analyse"))
        self.sidebar.addItem(QListWidgetItem("Historique"))
        self.sidebar.addItem(QListWidgetItem("Détection Temps Réel"))
        self.sidebar.currentRowChanged.connect(self.display_page)
        main_layout.addWidget(self.sidebar, 1)

        # Pages principales
        self.pages = QStackedWidget()
        self.analyse_page = self.create_analyse_page()
        self.historique_page = self.create_historique_page()
        self.realtime_page = self.create_realtime_detection_page()
       

        self.pages.addWidget(self.analyse_page)
        self.pages.addWidget(self.historique_page) 
        self.pages.addWidget(self.realtime_page)
        main_layout.addWidget(self.pages, 3)

        self.setLayout(main_layout)
        self.load_historique()

    def create_analyse_page(self):
        page = QWidget()
        layout = QVBoxLayout()
        
        self.upload_button = QPushButton("Déposer une image")
        self.upload_button.clicked.connect(self.upload_image)
        layout.addWidget(self.upload_button)
        
        self.image_label = QLabel("Aucune image chargée")
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.image_label)
        
        self.analyze_button = QPushButton("Analyser")
        self.analyze_button.clicked.connect(self.analyze_image)
        layout.addWidget(self.analyze_button)
        
        self.yolo_image_label = QLabel()
        self.yolo_image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.yolo_image_label)

        self.result_label = QLabel()
        layout.addWidget(self.result_label)
        
        page.setLayout(layout)
        return page

    def create_historique_page(self):
        page = QWidget()
        layout = QVBoxLayout()
        
        self.history_list = QListWidget()
        layout.addWidget(self.history_list)
        
        page.setLayout(layout)
        return page

    # Reste du code ...


    def create_realtime_detection_page(self):
        page = QWidget()
        layout = QVBoxLayout()
    
        self.camera_selector = QListWidget()
        self.detect_available_cameras()
        layout.addWidget(self.camera_selector)
    
        self.start_button = QPushButton("Démarrer Détection")
        self.start_button.clicked.connect(self.start_realtime_detection)
        layout.addWidget(self.start_button)
    
        self.stop_button = QPushButton("Arrêter Détection")
        self.stop_button.clicked.connect(self.stop_realtime_detection)
        self.stop_button.setEnabled(False)
        layout.addWidget(self.stop_button)
    
        self.video_label = QLabel()
        layout.addWidget(self.video_label)
    
        page.setLayout(layout)
        return page

    def upload_image(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Choisir une image", "", "Images (*.png *.jpg *.jpeg)")
        if file_path:
            self.image_path = file_path
            pixmap = QPixmap(file_path)
            self.image_label.setPixmap(pixmap.scaled(300, 300, Qt.AspectRatioMode.KeepAspectRatio))

    def analyze_image(self):
        if not hasattr(self, 'image_path'):
            QMessageBox.warning(self, "Erreur", "Veuillez d'abord déposer une image")
            return

        image = Image.open(self.image_path).convert("RGB")
        res_image = image.resize(IMG_SIZE)
        res_image = np.array(res_image) / 255.0
        res_image = np.expand_dims(res_image, axis=0)

        prediction = model.predict(res_image)
        result = "Défectueux" if prediction[0][0] < 0.5 else "Non Défectueux"
        image_name = basename(self.image_path) 
        # Sauvegarde en base de données
        
        
        
        if result == "Défectueux":
            self.result_label.setText("⚠ Votre soudure comporte un défaut")
            self.result_label.setStyleSheet("color: red; font-weight: bold")
            self.detect_yolo(image, image_name)
        else:
            self.result_label.setText("✅ Votre soudure est parfaite")
            self.result_label.setStyleSheet("color: green; font-weight: bold")
            self.yolo_image_label.clear()
            conn = sqlite3.connect("historique.db")
            cursor = conn.cursor()
            cursor.execute("INSERT INTO analyses (image_name, result) VALUES (?, ?)", (image_name, result))
            conn.commit()
            conn.close()
            self.load_historique()

    def detect_yolo(self, image, image_name):
        image_np = np.array(image)  # Convertir en tableau numpy
        orig_width, orig_height = image.size  # Taille originale de l'image
    
        # Redimensionner en 640x640 pour YOLO mais garder les proportions en mémoire
        image_resized = cv2.resize(image_np, (640, 640))
        image_resized = cv2.cvtColor(image_resized, cv2.COLOR_RGB2BGR)
    
        # Conversion en tenseur pour YOLO
        image_tensor = torch.from_numpy(image_resized).float() / 255.0
        image_tensor = image_tensor.permute(2, 0, 1).unsqueeze(0)
    
        with torch.no_grad():
            results = yolo_model.predict(image_tensor)
    
        image_with_boxes = image.copy()  # Copie de l'image d'origine pour l'annotation
        draw = ImageDraw.Draw(image_with_boxes)
    
        # Calcul des facteurs d'échelle pour ramener les coordonnées des boîtes à l'image originale
        scale_x = orig_width / 640
        scale_y = orig_height / 640
        result = ""
        found_defect = False
        defect_type = ""
        
        for result in results:
            if len(result.boxes) > 0:  # Si YOLO trouve des boîtes
                found_defect = True
                for box, cls  in zip(result.boxes.xyxy.cpu().numpy(), result.boxes.cls.cpu().numpy()):
                    x1, y1, x2, y2 = box.tolist()
                    class_id = int(cls)  # ID de la classe détectée (de 0 à 4, selon ton `data.yaml`)
                    class_name = ['ST_INF', 'SL PLI', 'STP', 'ST_Sup', 'ST_Sup_Pli'][class_id]  # Nom de la classe
        
                    # Ajustement des boîtes à la taille d'origine
                    x1 *= scale_x
                    y1 *= scale_y
                    x2 *= scale_x
                    y2 *= scale_y
                    
                    defect_type = class_name
        
                    draw.rectangle([x1, y1, x2, y2], outline="red", width=3)
        if found_defect:
            self.result_label.setText(f"⚠ Votre soudure comporte un défaut : {defect_type}")
            self.result_label.setStyleSheet("color: red; font-weight: bold")
            # Convertir l'image annotée en QPixmap pour l'affichage
            img_byte_arr = io.BytesIO()
            image_with_boxes.save(img_byte_arr, format='PNG')
            pixmap = QPixmap()
            pixmap.loadFromData(img_byte_arr.getvalue())
            result = f"Défectueux : {defect_type}"
        
            # Afficher l'image annotée dans QLabel dédié
            self.yolo_image_label.setPixmap(pixmap.scaled(300, 300, Qt.AspectRatioMode.KeepAspectRatio))
        else:
            self.result_label.setText("✅ Votre soudure est parfaite")
            self.result_label.setStyleSheet("color: green; font-weight: bold")
            self.yolo_image_label.clear()  # Efface l'image
            result = "Non Défectueux"
            
        conn = sqlite3.connect("historique.db")
        cursor = conn.cursor()
        cursor.execute("INSERT INTO analyses (image_name, result) VALUES (?, ?)", (image_name, result))
        conn.commit()
        conn.close()
        self.load_historique()
            




    def load_historique(self):
        self.history_list.clear()
        conn = sqlite3.connect("historique.db")
        cursor = conn.cursor()
        cursor.execute("SELECT image_name, result FROM analyses")
        for image_name, result in cursor.fetchall():
            self.history_list.addItem(f"{image_name} - {result}")
            self.history_list.addItem("--------------------------------------------------")
        conn.close()
        
    

    
    def detect_available_cameras(self):
        self.camera_selector.clear()
        for i in range(5):  # Vérifie les 5 premières caméras
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                self.camera_selector.addItem(f"Caméra {i}")
                cap.release()
    
    def start_realtime_detection(self):
        selected_camera = self.camera_selector.currentRow()
        if selected_camera == -1:
            QMessageBox.warning(self, "Erreur", "Sélectionnez une caméra")
            return
    
        self.running = True
        self.start_button.setEnabled(False)
        self.stop_button.setEnabled(True)
    
        self.thread = threading.Thread(target=self.detect_yolo_realtime, args=(selected_camera,))
        self.thread.start()
    
    def stop_realtime_detection(self):
        self.running = False
        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)
    
    def detect_yolo_realtime(self, camera_index):
        cap = cv2.VideoCapture(camera_index)
        while self.running and cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
    
            # Convertir en RGB
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            image = Image.fromarray(frame_rgb)
    
            # YOLO detection
            results = yolo_model(image)
            draw = ImageDraw.Draw(image)
    
            for result in results:
                for box, cls in zip(result.boxes.xyxy.cpu().numpy(), result.boxes.cls.cpu().numpy()):
                    x1, y1, x2, y2 = box
                    class_id = int(cls)
                    class_name = ['ST_INF', 'SL PLI', 'STP', 'ST_Sup', 'ST_Sup_Pli'][class_id]
    
                    draw.rectangle([x1, y1, x2, y2], outline="red", width=3)
                    draw.text((x1, y1 - 10), class_name, fill="red")
    
            # Convertir pour PyQt
            img_byte_arr = io.BytesIO()
            image.save(img_byte_arr, format='PNG')
            pixmap = QPixmap()
            pixmap.loadFromData(img_byte_arr.getvalue())
    
            self.video_label.setPixmap(pixmap.scaled(640, 480, Qt.AspectRatioMode.KeepAspectRatio))
    
        cap.release()

    def display_page(self, index):
        if index == 2:  # Détection en temps réel
            self.detect_available_cameras()
        self.pages.setCurrentIndex(index)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())

