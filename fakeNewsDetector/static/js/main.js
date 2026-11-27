// AI Fake News & Deepfake Detection System JavaScript Core

document.addEventListener('DOMContentLoaded', () => {
    // 1. Theme Management (Dark/Light mode)
    const themeToggleBtn = document.getElementById('theme-toggle-btn');
    const themeIcon = document.getElementById('theme-icon');
    const currentTheme = localStorage.getItem('theme') || 'dark';

    document.documentElement.setAttribute('data-theme', currentTheme);
    updateThemeIcon(currentTheme);

    if (themeToggleBtn) {
        themeToggleBtn.addEventListener('click', () => {
            const activeTheme = document.documentElement.getAttribute('data-theme');
            const newTheme = activeTheme === 'dark' ? 'light' : 'dark';
            document.documentElement.setAttribute('data-theme', newTheme);
            localStorage.setItem('theme', newTheme);
            updateThemeIcon(newTheme);
        });
    }

    function updateThemeIcon(theme) {
        if (!themeIcon) return;
        if (theme === 'dark') {
            themeIcon.className = 'fas fa-sun text-warning';
        } else {
            themeIcon.className = 'fas fa-moon text-primary';
        }
    }

    // 2. Mobile Sidebar Toggle
    const sidebarToggleBtn = document.getElementById('sidebarCollapse');
    const sidebar = document.getElementById('sidebar');

    if (sidebarToggleBtn && sidebar) {
        sidebarToggleBtn.addEventListener('click', () => {
            sidebar.classList.toggle('active');
        });
    }

    // 3. Multi-format File Input Reader & Live Preview
    const fileInput = document.getElementById('file_upload');
    const articleTextArea = document.getElementById('article_text');
    const fileDetailsText = document.getElementById('file-details');
    const clientPreviewContainer = document.getElementById('client-file-preview');

    if (fileInput) {
        fileInput.addEventListener('change', (e) => {
            const file = e.target.files[0];
            if (!file) return;

            const name = file.name.toLowerCase();
            const sizeKb = (file.size / 1024).toFixed(1);

            // Text files (.txt)
            if (name.endsWith('.txt')) {
                const reader = new FileReader();
                reader.onload = function(event) {
                    if (articleTextArea) articleTextArea.value = event.target.result;
                    if (fileDetailsText) {
                        fileDetailsText.innerHTML = `<span class="badge bg-success"><i class="fas fa-file-alt me-1"></i> ${file.name} (${sizeKb} KB)</span>`;
                    }
                };
                reader.readAsText(file);
                if (clientPreviewContainer) clientPreviewContainer.innerHTML = '';
            } 
            // Image files (PNG, JPG, JPEG, WEBP, GIF)
            else if (name.match(/\.(png|jpg|jpeg|webp|gif)$/)) {
                if (fileDetailsText) {
                    fileDetailsText.innerHTML = `<span class="badge bg-info"><i class="fas fa-image me-1"></i> Image: ${file.name} (${sizeKb} KB)</span>`;
                }
                if (clientPreviewContainer) {
                    const imgUrl = URL.createObjectURL(file);
                    clientPreviewContainer.innerHTML = `
                        <div class="mt-2 p-2 border border-secondary rounded bg-dark text-center">
                            <span class="small text-secondary d-block mb-1">Selected Image:</span>
                            <img src="${imgUrl}" style="max-height: 180px; max-width: 100%; border-radius: 6px; object-fit: contain;" alt="Selected Image">
                        </div>`;
                }
            } 
            // Video files (MP4, MOV, WEBM, AVI, MKV)
            else if (name.match(/\.(mp4|mov|avi|mkv|webm)$/)) {
                if (fileDetailsText) {
                    fileDetailsText.innerHTML = `<span class="badge bg-warning text-dark"><i class="fas fa-video me-1"></i> Video: ${file.name} (${sizeKb} KB)</span>`;
                }
                if (clientPreviewContainer) {
                    const vidUrl = URL.createObjectURL(file);
                    clientPreviewContainer.innerHTML = `
                        <div class="mt-2 p-2 border border-secondary rounded bg-dark text-center">
                            <span class="small text-secondary d-block mb-1">Selected Video:</span>
                            <video src="${vidUrl}" controls style="max-height: 180px; max-width: 100%; border-radius: 6px;"></video>
                        </div>`;
                }
            } 
            else {
                if (fileDetailsText) {
                    fileDetailsText.innerHTML = `<span class="badge bg-secondary">${file.name} (${sizeKb} KB)</span>`;
                }
                if (clientPreviewContainer) clientPreviewContainer.innerHTML = '';
            }
        });
    }

    // 4. Safe Form Submit Button Handling (Never freeze or disable permanently)
    const predictionForm = document.getElementById('predictionForm');
    const submitBtn = document.getElementById('submitBtn');

    if (predictionForm && submitBtn) {
        predictionForm.addEventListener('submit', (e) => {
            const textVal = articleTextArea ? articleTextArea.value.trim() : '';
            const fileVal = fileInput && fileInput.files && fileInput.files.length > 0;

            if (!textVal && !fileVal) {
                e.preventDefault();
                alert('Please enter a claim or select a file to analyze.');
                return;
            }

            // Show inline loader inside the button without blocking the screen
            submitBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span> Running AI Analysis...';
            submitBtn.style.pointerEvents = 'none';
        });
    }

    // Ensure button is reset on page load or when navigated back
    window.addEventListener('pageshow', () => {
        if (submitBtn) {
            submitBtn.innerHTML = '<i class="fas fa-wand-magic-sparkles me-2"></i> Run AI Truth Analysis';
            submitBtn.style.pointerEvents = 'auto';
        }
        const overlay = document.getElementById('loading-overlay');
        if (overlay) {
            overlay.style.display = 'none';
        }
    });
});
