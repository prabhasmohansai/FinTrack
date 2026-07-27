/* main.js - Core application scripts */

document.addEventListener('DOMContentLoaded', () => {
    // 1. Light / Dark Theme Management
    const themeToggleBtn = document.getElementById('themeToggleBtn');
    const themeToggleIcon = document.getElementById('themeToggleIcon');
    const htmlElement = document.documentElement;

    const getSavedTheme = () => {
        const savedTheme = localStorage.getItem('theme');
        if (savedTheme) {
            return savedTheme;
        }
        return window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
    };

    const applyTheme = (theme) => {
        htmlElement.setAttribute('data-theme', theme);
        localStorage.setItem('theme', theme);
        
        if (theme === 'dark') {
            themeToggleIcon.className = 'bi bi-sun';
            themeToggleBtn.title = 'Switch to Light Theme';
        } else {
            themeToggleIcon.className = 'bi bi-moon-stars';
            themeToggleBtn.title = 'Switch to Dark Theme';
        }
    };

    const activeTheme = getSavedTheme();
    applyTheme(activeTheme);

    if (themeToggleBtn) {
        themeToggleBtn.addEventListener('click', () => {
            const currentTheme = htmlElement.getAttribute('data-theme');
            const targetTheme = currentTheme === 'dark' ? 'light' : 'dark';
            applyTheme(targetTheme);
            
            document.dispatchEvent(new CustomEvent('themeChanged', { detail: { theme: targetTheme } }));
        });
    }

    // 2. Alert Dismissal Timer
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 6000);
    });
});
