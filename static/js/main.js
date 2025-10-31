// Main JavaScript file for the PDF Q&A System

// Global utility functions
window.PDFQASystem = {
    // Format file size for display
    formatFileSize: function(bytes) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    },

    // Validate file type and size
    validateFile: function(file) {
        const maxSize = 16 * 1024 * 1024; // 16MB
        const allowedTypes = ['application/pdf'];
        
        if (!allowedTypes.includes(file.type)) {
            return { valid: false, message: 'Please select a PDF file.' };
        }
        
        if (file.size > maxSize) {
            return { valid: false, message: 'File size must be less than 16MB.' };
        }
        
        return { valid: true };
    },

    // Show notification
    showNotification: function(message, type = 'info') {
        const alertDiv = document.createElement('div');
        alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
        alertDiv.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;
        
        // Insert at the top of the main container
        const container = document.querySelector('.container');
        const firstElement = container.firstElementChild;
        container.insertBefore(alertDiv, firstElement);
        
        // Auto-dismiss after 5 seconds
        setTimeout(() => {
            if (alertDiv.parentNode) {
                alertDiv.remove();
            }
        }, 5000);
    },

    // Language detection helper
    detectLanguage: function(text) {
        // Simple client-side language detection
        const devanagariPattern = /[\u0900-\u097F]/;
        const teluguPattern = /[\u0C00-\u0C7F]/;
        
        if (teluguPattern.test(text)) {
            return 'te';
        } else if (devanagariPattern.test(text)) {
            // Could be Hindi or Marathi - let server handle distinction
            return 'hi';
        } else {
            return 'en';
        }
    },

    // Copy text to clipboard
    copyToClipboard: function(text) {
        navigator.clipboard.writeText(text).then(() => {
            this.showNotification('Text copied to clipboard!', 'success');
        }).catch(() => {
            this.showNotification('Failed to copy text.', 'warning');
        });
    }
};

// Initialize tooltips and popovers
document.addEventListener('DOMContentLoaded', function() {
    // Initialize Bootstrap tooltips
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function(tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Initialize Bootstrap popovers
    const popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    popoverTriggerList.map(function(popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });

    // File input validation
    const fileInputs = document.querySelectorAll('input[type="file"]');
    fileInputs.forEach(input => {
        input.addEventListener('change', function(e) {
            const file = e.target.files[0];
            if (file) {
                const validation = PDFQASystem.validateFile(file);
                if (!validation.valid) {
                    PDFQASystem.showNotification(validation.message, 'danger');
                    e.target.value = '';
                } else {
                    // Show file info
                    const fileInfo = `Selected: ${file.name} (${PDFQASystem.formatFileSize(file.size)})`;
                    PDFQASystem.showNotification(fileInfo, 'info');
                }
            }
        });
    });

    // Add keyboard shortcuts
    document.addEventListener('keydown', function(e) {
        // Ctrl/Cmd + U for upload page
        if ((e.ctrlKey || e.metaKey) && e.key === 'u') {
            e.preventDefault();
            window.location.href = '/upload';
        }
        
        // Ctrl/Cmd + H for home page
        if ((e.ctrlKey || e.metaKey) && e.key === 'h') {
            e.preventDefault();
            window.location.href = '/';
        }
    });

    // Add smooth scrolling for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });

    // Auto-resize textareas
    const textareas = document.querySelectorAll('textarea');
    textareas.forEach(textarea => {
        textarea.addEventListener('input', function() {
            this.style.height = 'auto';
            this.style.height = this.scrollHeight + 'px';
        });
    });

    // Add loading states to forms
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function() {
            const submitButtons = form.querySelectorAll('button[type="submit"]');
            submitButtons.forEach(button => {
                if (!button.disabled) {
                    const originalText = button.innerHTML;
                    button.disabled = true;
                    button.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Processing...';
                    
                    // Restore button after timeout (fallback)
                    setTimeout(() => {
                        button.disabled = false;
                        button.innerHTML = originalText;
                    }, 30000);
                }
            });
        });
    });
});

// Handle window resize for responsive adjustments
window.addEventListener('resize', function() {
    // Adjust chat history height on mobile
    const chatHistory = document.getElementById('chatHistory');
    if (chatHistory && window.innerWidth < 768) {
        chatHistory.style.height = '300px';
    } else if (chatHistory) {
        chatHistory.style.height = '500px';
    }
});

// Handle network status
window.addEventListener('online', function() {
    PDFQASystem.showNotification('Connection restored!', 'success');
});

window.addEventListener('offline', function() {
    PDFQASystem.showNotification('Connection lost. Please check your internet connection.', 'warning');
});

// Export for use in other scripts
window.PDFQASystem = PDFQASystem;
