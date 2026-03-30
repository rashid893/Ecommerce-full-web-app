/* LuxeShop — Main JS */

document.addEventListener('DOMContentLoaded', function () {

  // Sticky header shadow on scroll
  const header = document.querySelector('.site-header');
  if (header) {
    window.addEventListener('scroll', function () {
      header.classList.toggle('scrolled', window.scrollY > 10);
    });
  }

  // Auto-dismiss messages after 4 seconds
  document.querySelectorAll('.alert.alert-dismissible').forEach(function (alert) {
    setTimeout(function () {
      const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
      if (bsAlert) bsAlert.close();
    }, 4000);
  });

  // AJAX Add to Cart
  document.querySelectorAll('form[action*="add_to_cart"]').forEach(function (form) {
    if (!form.closest('.product-card-actions')) return;
    form.addEventListener('submit', function (e) {
      const btn = form.querySelector('button[type="submit"]');
      if (!btn) return;
      e.preventDefault();
      const url = form.action;
      const data = new FormData(form);

      fetch(url, {
        method: 'POST',
        body: data,
        headers: { 'X-Requested-With': 'XMLHttpRequest' }
      })
      .then(r => r.json())
      .then(res => {
        if (res.success) {
          // Update cart badge
          document.querySelectorAll('.cart-badge').forEach(b => b.textContent = res.cart_count || '');
          // Flash button
          const icon = btn.querySelector('i');
          if (icon) {
            icon.classList.remove('fa-shopping-bag');
            icon.classList.add('fa-check');
            setTimeout(() => {
              icon.classList.remove('fa-check');
              icon.classList.add('fa-shopping-bag');
            }, 1200);
          }
          showToast(res.message, 'success');
        } else {
          showToast(res.message, 'danger');
        }
      })
      .catch(() => {
        // Fallback to normal submit
        form.submit();
      });
    });
  });

  // AJAX Wishlist toggle
  document.querySelectorAll('.wishlist-btn').forEach(function (btn) {
    btn.addEventListener('click', function (e) {
      e.preventDefault();
      const productId = btn.dataset.productId;
      if (!productId) return;
      const url = `/wishlist/toggle/${productId}/`;
      fetch(url, {
        method: 'POST',
        headers: {
          'X-Requested-With': 'XMLHttpRequest',
          'X-CSRFToken': getCsrf()
        }
      })
      .then(r => r.json())
      .then(res => {
        if (res.success) {
          const icon = btn.querySelector('i');
          if (icon) {
            icon.classList.toggle('far', !res.added);
            icon.classList.toggle('fas', res.added);
            icon.style.color = res.added ? '#dc2626' : '';
          }
          // Update wishlist badge
          document.querySelectorAll('.wishlist-badge').forEach(b => {
            let count = parseInt(b.textContent || '0');
            b.textContent = res.added ? count + 1 : Math.max(0, count - 1);
          });
          showToast(res.message, res.added ? 'success' : 'info');
        }
      });
    });
  });

  // Product image gallery keyboard navigation
  document.addEventListener('keydown', function (e) {
    const thumbs = document.querySelectorAll('.gallery-thumb');
    if (!thumbs.length) return;
    const active = Array.from(thumbs).findIndex(t => t.classList.contains('active'));
    if (e.key === 'ArrowRight' && active < thumbs.length - 1) {
      thumbs[active + 1].click();
    }
    if (e.key === 'ArrowLeft' && active > 0) {
      thumbs[active - 1].click();
    }
  });

  // Quantity input keyboard restriction
  document.querySelectorAll('.qty-input, .qty-input-sm').forEach(input => {
    input.addEventListener('change', function () {
      if (parseInt(this.value) < 1 || isNaN(parseInt(this.value))) {
        this.value = 1;
      }
    });
  });

});

// Toast notification
function showToast(message, type) {
  const container = document.getElementById('toast-container') || createToastContainer();
  const toast = document.createElement('div');
  toast.className = `toast align-items-center text-bg-${type} border-0 show mb-2`;
  toast.setAttribute('role', 'alert');
  toast.innerHTML = `
    <div class="d-flex">
      <div class="toast-body">${message}</div>
      <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
    </div>`;
  container.appendChild(toast);
  setTimeout(() => { toast.classList.remove('show'); setTimeout(() => toast.remove(), 300); }, 3000);
}

function createToastContainer() {
  const div = document.createElement('div');
  div.id = 'toast-container';
  div.style.cssText = 'position:fixed;bottom:20px;right:20px;z-index:9999;min-width:280px';
  document.body.appendChild(div);
  return div;
}

function getCsrf() {
  const cookie = document.cookie.split(';').find(c => c.trim().startsWith('csrftoken='));
  return cookie ? cookie.split('=')[1] : '';
}
