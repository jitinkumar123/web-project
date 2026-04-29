// Admin Dashboard Functions

/**
 * Toggle the visibility of the add product form
 */
function toggleForm() {
    const form = document.getElementById('addProductForm');
    if (form) {
        form.style.display = form.style.display === 'none' ? 'block' : 'none';
    }
}

/**
 * Initialize alert close buttons
 */
function initAlerts() {
    const alertCloseButtons = document.querySelectorAll('.alert-close');
    alertCloseButtons.forEach(closeBtn => {
        closeBtn.addEventListener('click', function() {
            this.parentElement.style.display = 'none';
        });
    });
}

/**
 * Initialize delete confirmation dialogs
 */
function initDeleteConfirmation() {
    const deleteButtons = document.querySelectorAll('[data-delete-confirm]');
    deleteButtons.forEach(btn => {
        btn.addEventListener('click', function(e) {
            if (!confirm('Are you sure you want to delete this product?')) {
                e.preventDefault();
            }
        });
    });
}

/**
 * Initialize image error handling
 */
function initImageErrorHandling() {
    const images = document.querySelectorAll('[data-error-handling]');
    images.forEach(img => {
        img.addEventListener('error', function() {
            this.src = '/static/images/placeholder.png';
        });
    });
}

/**
 * Initialize toggle form buttons
 */
function initToggleFormButtons() {
    const toggleBtn = document.getElementById('toggleFormBtn');
    const cancelBtn = document.getElementById('cancelFormBtn');
    if (toggleBtn) toggleBtn.addEventListener('click', toggleForm);
    if (cancelBtn) cancelBtn.addEventListener('click', toggleForm);
}

/**
 * Initialize all admin page features
 */
function initAdmin() {
    initAlerts();
    initDeleteConfirmation();
    initImageErrorHandling();
    initToggleFormButtons();
}

// Run initialization when DOM is ready
document.addEventListener('DOMContentLoaded', initAdmin);
