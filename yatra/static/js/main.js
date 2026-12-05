/**
 * YATRA - Main JavaScript
 * Global utilities, form handling, UI enhancements
 */

(function() {
    'use strict';

    // ============================================
    // Global Utilities
    // ============================================

    /**
     * Get CSRF token from cookie
     */
    function getCsrfToken() {
        const name = 'csrftoken';
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }

    /**
     * Show toast notification
     */
    function showToast(message, type = 'info', duration = 3000) {
        const container = document.getElementById('toast-container') || createToastContainer();
        const toast = document.createElement('div');
        toast.className = `toast align-items-center text-white bg-${type} border-0`;
        toast.setAttribute('role', 'alert');
        toast.setAttribute('aria-live', 'assertive');
        toast.setAttribute('aria-atomic', 'true');
        toast.innerHTML = `
            <div class="d-flex">
                <div class="toast-body">${message}</div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
            </div>
        `;
        container.appendChild(toast);
        const bsToast = new bootstrap.Toast(toast, { delay: duration });
        bsToast.show();
        toast.addEventListener('hidden.bs.toast', () => toast.remove());
    }

    function createToastContainer() {
        const container = document.createElement('div');
        container.id = 'toast-container';
        container.className = 'toast-container position-fixed bottom-0 end-0 p-3';
        container.style.zIndex = '1080';
        document.body.appendChild(container);
        return container;
    }

    /**
     * Format date as "X time ago"
     */
    function timeAgo(dateString) {
        const date = new Date(dateString);
        const now = new Date();
        const seconds = Math.floor((now - date) / 1000);

        if (seconds < 60) return 'just now';
        const minutes = Math.floor(seconds / 60);
        if (minutes < 60) return `${minutes}m ago`;
        const hours = Math.floor(minutes / 60);
        if (hours < 24) return `${hours}h ago`;
        const days = Math.floor(hours / 24);
        if (days < 30) return `${days}d ago`;
        const months = Math.floor(days / 30);
        if (months < 12) return `${months}mo ago`;
        return `${Math.floor(months / 12)}y ago`;
    }

    /**
     * Debounce function
     */
    function debounce(func, wait) {
        let timeout;
        return function(...args) {
            clearTimeout(timeout);
            timeout = setTimeout(() => func.apply(this, args), wait);
        };
    }

    // ============================================
    // Form Enhancements
    // ============================================

    /**
     * Auto-focus first invalid field on form submit
     */
    function enhanceForms() {
        document.querySelectorAll('form').forEach(form => {
            form.addEventListener('submit', function(e) {
                if (!form.checkValidity()) {
                    e.preventDefault();
                    e.stopPropagation();
                    const firstInvalid = form.querySelector(':invalid');
                    if (firstInvalid) {
                        firstInvalid.focus();
                        firstInvalid.scrollIntoView({ behavior: 'smooth', block: 'center' });
                    }
                }
                form.classList.add('was-validated');
            });
        });
    }

    /**
     * Character counter for textareas
     */
    function initCharCounters() {
        document.querySelectorAll('[data-max-length]').forEach(textarea => {
            const maxLength = parseInt(textarea.dataset.maxLength);
            const counter = document.createElement('div');
            counter.className = 'form-text text-end';
            counter.innerHTML = `<span class="current">${textarea.value.length}</span>/${maxLength}`;
            textarea.parentNode.appendChild(counter);

            textarea.addEventListener('input', function() {
                const current = counter.querySelector('.current');
                current.textContent = this.value.length;
                if (this.value.length > maxLength * 0.9) {
                    current.classList.add('text-warning');
                }
                if (this.value.length >= maxLength) {
                    current.classList.replace('text-warning', 'text-danger');
                } else {
                    current.classList.remove('text-danger', 'text-warning');
                }
            });
        });
    }

    /**
     * File input preview
     */
    function initFilePreviews() {
        document.querySelectorAll('input[type="file"][data-preview]').forEach(input => {
            const previewId = input.dataset.preview;
            const preview = document.getElementById(previewId);

            input.addEventListener('change', function() {
                if (preview && this.files[0]) {
                    const file = this.files[0];
                    if (file.type.startsWith('image/')) {
                        const reader = new FileReader();
                        reader.onload = e => {
                            preview.src = e.target.result;
                            preview.style.display = 'block';
                        };
                        reader.readAsDataURL(file);
                    }
                }
            });
        });
    }

    // ============================================
    // Table Enhancements
    // ============================================

    /**
     * Sortable tables (simple client-side)
     */
    function initSortableTables() {
        document.querySelectorAll('table[data-sortable]').forEach(table => {
            const headers = table.querySelectorAll('th[data-sort]');
            headers.forEach(th => {
                th.style.cursor = 'pointer';
                th.innerHTML += ' <i class="bi bi-arrow-down-up text-muted" style="font-size: 0.7rem;"></i>';
                th.addEventListener('click', () => sortTable(table, th));
            });
        });
    }

    function sortTable(table, header) {
        const column = header.dataset.sort;
        const tbody = table.querySelector('tbody');
        const rows = Array.from(tbody.querySelectorAll('tr'));
        const isAsc = header.classList.toggle('sort-asc');
        header.classList.toggle('sort-desc', !isAsc);

        // Reset other headers
        table.querySelectorAll('th[data-sort]').forEach(th => {
            if (th !== header) {
                th.classList.remove('sort-asc', 'sort-desc');
            }
        });

        rows.sort((a, b) => {
            const aVal = a.querySelector(`td:nth-child(${Array.from(header.parentNode.children).indexOf(header) + 1})`).textContent.trim();
            const bVal = b.querySelector(`td:nth-child(${Array.from(header.parentNode.children).indexOf(header) + 1})`).textContent.trim();
            return isAsc ? aVal.localeCompare(bVal, undefined, { numeric: true }) : bVal.localeCompare(aVal, undefined, { numeric: true });
        });

        rows.forEach(row => tbody.appendChild(row));
    }

    // ============================================
    // Confirmation Dialogs
    // ============================================

    /**
     * Add confirmation to delete buttons
     */
    function initConfirmations() {
        document.querySelectorAll('[data-confirm]').forEach(el => {
            el.addEventListener('click', function(e) {
                const message = this.dataset.confirm || 'Are you sure?';
                if (!confirm(message)) {
                    e.preventDefault();
                }
            });
        });
    }

    // ============================================
    // AJAX Helpers
    // ============================================

    /**
     * POST request with CSRF
     */
    async function postJson(url, data) {
        const response = await fetch(url, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCsrfToken(),
            },
            body: JSON.stringify(data),
        });
        return response.json();
    }

    /**
     * DELETE request with CSRF
     */
    async function deleteJson(url) {
        const response = await fetch(url, {
            method: 'DELETE',
            headers: {
                'X-CSRFToken': getCsrfToken(),
            },
        });
        return response.json();
    }

    // ============================================
    // Initialize on DOM Ready
    // ============================================

    document.addEventListener('DOMContentLoaded', function() {
        enhanceForms();
        initCharCounters();
        initFilePreviews();
        initSortableTables();
        initConfirmations();

        // Auto-dismiss alerts
        document.querySelectorAll('.alert[data-auto-dismiss]').forEach(alert => {
            const delay = parseInt(alert.dataset.autoDismiss) || 3000;
            setTimeout(() => {
                const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
                if (bsAlert) bsAlert.close();
            }, delay);
        });

        // Add loading state to buttons with data-loading
        document.querySelectorAll('[data-loading]').forEach(btn => {
            btn.addEventListener('click', function() {
                const originalText = this.innerHTML;
                this.disabled = true;
                this.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Loading...';
                // Re-enable after 10s as fallback
                setTimeout(() => {
                    this.disabled = false;
                    this.innerHTML = originalText;
                }, 10000);
            });
        });

        // Smooth scroll for anchor links
        document.querySelectorAll('a[href^="#"]').forEach(anchor => {
            anchor.addEventListener('click', function(e) {
                const target = document.querySelector(this.getAttribute('href'));
                if (target) {
                    e.preventDefault();
                    target.scrollIntoView({ behavior: 'smooth', block: 'start' });
                }
            });
        });
    });

    // ============================================
    // Export for global use
    // ============================================
    window.YATRA = {
        showToast,
        getCsrfToken,
        postJson,
        deleteJson,
        timeAgo,
        debounce,
    };
})();