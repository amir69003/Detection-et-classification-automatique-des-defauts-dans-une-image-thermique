const API_URL = "http://127.0.0.1:8000/";

document.addEventListener("DOMContentLoaded", () => {
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    const fileInfo = document.getElementById('file-info');
    const fileName = document.getElementById('file-name');
    const analyzeBtn = document.getElementById('analyze-btn');
    const resultText = document.getElementById('result-text');
    const resultSection = document.getElementById('result');
    const imageContainer = document.getElementById('image-container');
    const resultImage = document.getElementById('result-image');

    dropZone.addEventListener('click', () => fileInput.click());

    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.classList.add('border-blue-500');
    });

    dropZone.addEventListener('dragleave', () => {
        dropZone.classList.remove('border-blue-500');
    });

    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropZone.classList.remove('border-blue-500');
        const file = e.dataTransfer.files[0];
        handleFile(file);
    });

    fileInput.addEventListener('change', (e) => {
        const file = e.target.files[0];
        handleFile(file);
    });

    function handleFile(file) {
        if (file && file.type.startsWith('image/')) {
            const reader = new FileReader();
            reader.readAsDataURL(file);

            fileName.textContent = file.name;
            fileInfo.classList.remove('hidden');
            analyzeBtn.classList.remove('hidden');
        }
    }

    analyzeBtn.addEventListener('click', () => {
        analyzeBtn.disabled = true; // Désactiver le bouton pendant l'analyse
        predictionDefault(fileInput.files[0]);
    });

    async function predictionDefault(file) {
        const formData = new FormData();
        formData.append("file", file);

        try {
            const response = await fetch(API_URL + "predict", {
                method: "POST",
                body: formData
            });

            const data = await response.json();
            if (data.prediction) {
                displayResult(data.prediction, file, data.yolo_image);
            }
        } catch (error) {
            console.error("Erreur lors de la prédiction:", error);
        } finally {
            analyzeBtn.disabled = false; // Réactiver le bouton après l'analyse
        }
    }

    function displayResult(prediction, file, yoloImageData) {
        resultText.textContent = prediction;

        if (prediction === "Défectueux") {
            resultText.style.color = "red";
            resultImage.classList.remove("border-green-900");
            resultImage.classList.add("border-red-900");
        } else {
            resultText.style.color = "green";
            resultImage.classList.remove("border-red-900");
            resultImage.classList.add("border-green-900");
        }

        if (yoloImageData) {
            resultImage.src = `data:image/png;base64,${yoloImageData}`;
        } else {
            const reader = new FileReader();
            reader.onload = function(e) {
                resultImage.src = e.target.result;
            };
            reader.readAsDataURL(file);
        }

        resultImage.classList.remove('hidden');
        resultSection.classList.remove('hidden');
        fileInfo.classList.add('hidden'); // Supprime le message "Fichier téléchargé"
        analyzeBtn.classList.add('hidden');

    }
});
