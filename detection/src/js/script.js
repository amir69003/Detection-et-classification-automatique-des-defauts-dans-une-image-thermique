document.addEventListener("DOMContentLoaded", () => {

    // Gestion du drag and drop
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    const fileInfo = document.getElementById('file-info');
    const fileName = document.getElementById('file-name');
    const successMessage = document.getElementById('success-message');
    const analyzeBtn = document.getElementById('analyze-btn');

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

            // Afficher le nom du fichier et message de succès
            fileName.textContent = file.name;
            fileInfo.classList.remove('hidden');

            // Afficher le bouton "Analyser"
            analyzeBtn.classList.remove('hidden');
        }
    }

    // Fonction de gestion du bouton "Analyser" (peut être personnalisée)
    analyzeBtn.addEventListener('click', () => {
        alert("Analyse en cours pour le fichier: " + fileName.textContent);
    });
});
