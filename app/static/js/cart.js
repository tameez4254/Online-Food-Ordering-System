/* =====================================================================
   cart.js - AJAX cart operations and UI updates
   ===================================================================== */

// ─── Update Cart Badge ─────────────────────────────────────────────────────
function updateCartBadge(count) {
  const badge = document.getElementById('cart-badge');
  if (!badge) return;
  badge.textContent = count;
  badge.style.display = count > 0 ? 'flex' : 'none';
  badge.classList.add('bump');
  setTimeout(() => badge.classList.remove('bump'), 300);
}

// ─── Fetch current cart count on page load ─────────────────────────────────
async function refreshCartCount() {
  try {
    const res = await fetch('/cart/count');
    if (res.ok) {
      const data = await res.json();
      updateCartBadge(data.count);
    }
  } catch (_) {}
}

// ─── Add to Cart ───────────────────────────────────────────────────────────
async function addToCart(menuItemId, restaurantId, btn) {
  const originalText = btn.innerHTML;
  btn.disabled = true;
  btn.innerHTML = '<span class="spinner-foodie"></span>';

  try {
    const res = await fetch('/cart/add', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ menu_item_id: menuItemId, restaurant_id: restaurantId })
    });
    const data = await res.json();

    if (data.conflict) {
      // Cross-restaurant conflict
      if (confirm(data.message + '\n\nClick OK to clear cart and add this item.')) {
        await fetch('/cart/clear', { method: 'POST' });
        const res2 = await fetch('/cart/add', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ menu_item_id: menuItemId, restaurant_id: restaurantId })
        });
        const data2 = await res2.json();
        if (data2.success) {
          updateCartBadge(data2.cart_count);
          showToast('Cart cleared and item added!', 'success');
        }
      }
    } else if (data.success) {
      updateCartBadge(data.cart_count);
      showToast('Item added to cart 🛒', 'success');
      btn.innerHTML = '✓ Added';
      btn.style.background = 'var(--secondary)';
      btn.style.color = 'white';
      btn.style.borderColor = 'var(--secondary)';
      setTimeout(() => {
        btn.innerHTML = originalText;
        btn.style = '';
        btn.disabled = false;
      }, 1800);
      return;
    } else {
      showToast(data.message || 'Failed to add item.', 'error');
    }
  } catch (err) {
    showToast('Network error. Please try again.', 'error');
  }

  btn.innerHTML = originalText;
  btn.disabled = false;
}

// ─── Update Item Quantity on Cart Page ─────────────────────────────────────
async function updateQuantity(itemId, action, rowEl) {
  try {
    const res = await fetch('/cart/update', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ item_id: itemId, action })
    });
    const data = await res.json();
    if (!data.success) return;

    if (data.empty) {
      window.location.reload();
      return;
    }

    // Update quantity display
    const qtyEl = rowEl.querySelector('.qty-val');
    if (action === 'inc' && qtyEl) qtyEl.textContent = parseInt(qtyEl.textContent) + 1;
    if (action === 'dec' && qtyEl) {
      const newVal = parseInt(qtyEl.textContent) - 1;
      if (newVal <= 0) {
        rowEl.style.opacity = '0';
        rowEl.style.transform = 'translateX(-20px)';
        setTimeout(() => rowEl.remove(), 250);
      } else {
        qtyEl.textContent = newVal;
      }
    }

    // Update price display
    updateCartTotals(data);
    updateCartBadge(data.cart_count);
  } catch (_) {
    showToast('Failed to update cart.', 'error');
  }
}

// ─── Remove Item from Cart ─────────────────────────────────────────────────
async function removeCartItem(itemId, rowEl) {
  rowEl.style.opacity = '0';
  rowEl.style.transform = 'translateX(-20px)';
  rowEl.style.transition = 'all 0.25s ease';

  try {
    const res = await fetch('/cart/remove', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ item_id: itemId })
    });
    const data = await res.json();
    setTimeout(() => {
      rowEl.remove();
      if (data.empty) window.location.reload();
      else {
        updateCartTotals(data);
        updateCartBadge(data.cart_count);
      }
    }, 250);
  } catch (_) {
    rowEl.style.opacity = '';
    rowEl.style.transform = '';
    showToast('Failed to remove item.', 'error');
  }
}

// ─── Update summary totals ─────────────────────────────────────────────────
function updateCartTotals(data) {
  const fmt = n => `₹${n.toFixed(2)}`;
  const subtotalEl = document.getElementById('cart-subtotal');
  const deliveryEl = document.getElementById('cart-delivery');
  const totalEl = document.getElementById('cart-total');
  if (subtotalEl) subtotalEl.textContent = fmt(data.subtotal);
  if (deliveryEl) deliveryEl.textContent = fmt(data.delivery_fee);
  if (totalEl) totalEl.textContent = fmt(data.total);
}

// ─── Init on DOM ready ─────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  refreshCartCount();
});
