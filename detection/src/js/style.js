document.addEventListener("DOMContentLoaded", () => {
    const tabs = document.querySelectorAll('nav a');
    const sections = document.querySelectorAll('section');

    tabs.forEach(tab => {
        tab.addEventListener('click', (e) => {
            e.preventDefault();
            sections.forEach(sec => sec.classList.add('hidden'));
            document.querySelector(tab.getAttribute('href')).classList.remove('hidden');
        });
    });

    document.querySelector('#import').classList.remove('hidden'); // Afficher la première section par défaut
});

