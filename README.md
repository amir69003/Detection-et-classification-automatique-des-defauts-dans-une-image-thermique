# 🚀 Présentation
Ce projet a pour objectif de **détecter et classifier automatiquement des fautes** (ou anomalies) à partir d’images.  
Il repose sur des techniques avancées de **Deep Learning**, combinant :

- 🧠 **Un modèle fine-tuné** sur un grand réseau de neurones convolutif (**CNN**) pour déterminer si une image contient une faute ou non.  
- 🔎 **YOLO (You Only Look Once)** pour une détection précise et localisée des fautes.  
- 🌐 **Une application web** intuitive permettant d’uploader une image et de visualiser les résultats.  
- 💻 **Une application exécutable** utilisable hors ligne, qui indique directement si une faute est détectée.  

---

# ✨ Fonctionnalités
- ✅ **Classification binaire** (faute / pas de faute) via un modèle CNN fine-tuné.  
- 🔎 **Détection précise** des zones de fautes grâce à YOLO.  
- 🌐 **Interface web** pour tester facilement en ligne.  
- 💻 **Application exécutable** pour utilisation locale sans dépendances lourdes.  
- 📊 **Résultats clairs et visuels** : affichage de l’image d’entrée, probabilité de faute, et localisation des anomalies.  

---

# 🛠️ Technologies utilisées
- **Langages** : Python, JavaScript (pour le front-end web)  
- **Frameworks ML/DL** : PyTorch / TensorFlow, YOLOv5/YOLOv8 (selon version utilisée)  
- **Web** : FastAPI / Flask (backend), HTML/CSS/JS (frontend)  
- **Interface locale** : PyInstaller / Streamlit (selon l’exécutable choisi)  
