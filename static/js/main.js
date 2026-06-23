(function () {
    const html = document.documentElement;
    const toggle = document.getElementById('themeToggle');
    const stored = localStorage.getItem('theme') || 'light';
    html.setAttribute('data-bs-theme', stored);

    if (toggle) {
        toggle.addEventListener('click', function () {
            const current = html.getAttribute('data-bs-theme');
            const next = current === 'dark' ? 'light' : 'dark';
            html.setAttribute('data-bs-theme', next);
            localStorage.setItem('theme', next);
            const icon = toggle.querySelector('i');
            if (icon) {
                icon.className = next === 'dark' ? 'bi bi-sun' : 'bi bi-moon-stars';
            }
        });
        const icon = toggle.querySelector('i');
        if (icon && stored === 'dark') {
            icon.className = 'bi bi-sun';
        }
    }
})();
