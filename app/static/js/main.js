/* =====================================================================
   main.js - Global utilities and Flash message handling
   ===================================================================== */

// ─── Toast System ──────────────────────────────────────────────────────────
function showToast(message, type = 'success', duration = 3500) {
  const icons = { success: '✓', error: '✕', warning: '⚠', info: 'ℹ' };
  let container = document.querySelector('.toast-container-foodie');
  if (!container) {
    container = document.createElement('div');
    container.className = 'toast-container-foodie';
    document.body.appendChild(container);
  }
  const toast = document.createElement('div');
  toast.className = `toast-foodie ${type}`;
  toast.innerHTML = `<span class="toast-icon">${icons[type] || icons.info}</span><span>${message}</span>`;
  container.appendChild(toast);
  setTimeout(() => {
    toast.classList.add('leaving');
    toast.addEventListener('animationend', () => toast.remove());
  }, duration);
}

// ─── Convert Flask flash messages to toasts ────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.flash-message').forEach(el => {
    const msg = el.dataset.message;
    const cat = el.dataset.category;
    const typeMap = { success: 'success', danger: 'error', warning: 'warning', info: 'info' };
    showToast(msg, typeMap[cat] || 'info');
    el.remove();
  });

  // Active nav link highlight
  const currentPath = window.location.pathname;
  document.querySelectorAll('.navbar-foodie .nav-link').forEach(link => {
    if (link.getAttribute('href') === currentPath) {
      link.classList.add('active');
    }
  });

  // Smooth scroll for anchor links
  document.querySelectorAll('a[href^="#"]').forEach(a => {
    a.addEventListener('click', e => {
      const target = document.querySelector(a.getAttribute('href'));
      if (target) {
        e.preventDefault();
        target.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }
    });
  });

  // Animate on scroll (simple fade-up)
  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.style.opacity = '1';
        entry.target.style.transform = 'translateY(0)';
      }
    });
  }, { threshold: 0.1 });

  document.querySelectorAll('.restaurant-card').forEach(card => {
    card.style.opacity = '0';
    card.style.transform = 'translateY(20px)';
    card.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
    observer.observe(card);
  });
});

// ─── Global confirm dialog ─────────────────────────────────────────────────
function confirmAction(message, callback) {
  if (window.confirm(message)) callback();
}
