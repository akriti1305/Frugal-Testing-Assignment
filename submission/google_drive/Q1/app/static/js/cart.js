/**
 * FrugalMart Shopping Cart Module
 * Features strict defensive response validation, accessible error boundaries,
 * state reconciliation, and optimistic UI rollback on payload corruption.
 */

(function () {
  'use strict';

  const { logDiagnostic, emit, getState } = window.FrugalState;

  // Cached last-known-valid cart state
  let lastValidCartState = {
    items: [],
    subtotal: 0,
    shipping: 0,
    discount: 0,
    total: 0,
    item_count: 0
  };

  /**
   * Defensive Validator: Guards against corrupted network responses,
   * malicious injections, fractional quantities (e.g. 2.5), or pricing mismatches.
   */
  function validateCartPayload(payload, context = 'unknown') {
    if (!payload || typeof payload !== 'object') {
      return { valid: false, reason: 'Payload is null or not a valid JSON object' };
    }

    if (!Array.isArray(payload.items)) {
      return { valid: false, reason: 'Cart items property is missing or not an array' };
    }

    if (
      typeof payload.subtotal !== 'number' ||
      typeof payload.total !== 'number' ||
      typeof payload.item_count !== 'number'
    ) {
      return { valid: false, reason: 'Cart summary fields (subtotal, total, item_count) must be numeric' };
    }

    // Inspect each cart item for corruption
    for (const item of payload.items) {
      if (!item.item_id || !item.product_id) {
        return { valid: false, reason: `Item missing identification keys (item_id or product_id)` };
      }

      // CRITICAL CHECK: Integer quantity enforcement (catches fractional numbers like 2.5)
      if (!Number.isInteger(item.quantity)) {
        return {
          valid: false,
          reason: `Integrity failure: quantity for item '${item.item_id}' is non-integer (${item.quantity})`
        };
      }

      if (item.quantity < 1 || item.quantity > 10) {
        return {
          valid: false,
          reason: `Quantity bounds failure: quantity ${item.quantity} outside allowed range [1, 10]`
        };
      }

      // Check price integrity
      if (typeof item.price !== 'number' || !Number.isFinite(item.price) || item.price < 0) {
        return {
          valid: false,
          reason: `Price integrity failure: invalid unit price for item '${item.item_id}' (${item.price})`
        };
      }

      // Check item total consistency
      const expectedItemTotal = item.price * item.quantity;
      if (item.total !== expectedItemTotal) {
        return {
          valid: false,
          reason: `Line-item calculation mismatch for '${item.item_id}': expected ${expectedItemTotal}, got ${item.total}`
        };
      }
    }

    // Reconcile overall mathematical integrity
    const derivedSubtotal = payload.items.reduce((acc, it) => acc + it.total, 0);
    if (derivedSubtotal !== payload.subtotal) {
      return {
        valid: false,
        reason: `Subtotal mismatch: items sum to ${derivedSubtotal}, but payload claims ${payload.subtotal}`
      };
    }

    const shipping = payload.shipping || 0;
    const discount = payload.discount || 0;
    if (payload.total !== derivedSubtotal + shipping - discount) {
      return {
        valid: false,
        reason: `Total mismatch: expected ${derivedSubtotal + shipping - discount}, but payload claims ${payload.total}`
      };
    }

    return { valid: true };
  }

  function showCartError(message, details = {}) {
    const errorBanner = document.getElementById('cart-error-banner');
    if (!errorBanner) return;

    errorBanner.style.display = 'block';
    errorBanner.innerHTML = `
      <div class="error-banner-content">
        <span class="error-icon" aria-hidden="true">⚠️</span>
        <div class="error-text">
          <strong>Security / Integrity Boundary Alert</strong>
          <p>${message}</p>
          <small class="error-meta">Reason: ${details.reason || 'Network payload anomaly detected'}</small>
        </div>
        <button type="button" class="btn-reconcile" data-testid="reconcile-cart-btn" onclick="FrugalCart.reconcileCart()">
          Reconcile Cart
        </button>
      </div>
    `;

    logDiagnostic('cart:error_boundary_mounted', { message, details });
    console.error(`[FrugalMart Integrity Guard] Error Boundary Active: ${message}`, details);
  }

  function hideCartError() {
    const errorBanner = document.getElementById('cart-error-banner');
    if (errorBanner) {
      errorBanner.style.display = 'none';
      errorBanner.innerHTML = '';
    }
  }

  function renderCart(cartState) {
    const drawer = document.getElementById('cart-drawer');
    const itemsContainer = document.getElementById('cart-items-container');
    const badge = document.getElementById('cart-badge-count');
    const subtotalEl = document.getElementById('cart-subtotal-val');
    const shippingEl = document.getElementById('cart-shipping-val');
    const totalEl = document.getElementById('cart-total-val');
    const emptyStateEl = document.getElementById('cart-empty-state');
    const footerEl = document.getElementById('cart-footer-summary');

    if (!itemsContainer) return;

    // Update global badge
    if (badge) {
      badge.textContent = String(cartState.item_count);
      badge.classList.toggle('badge-active', cartState.item_count > 0);
    }

    // Toggle empty state vs list
    if (cartState.items.length === 0) {
      if (emptyStateEl) emptyStateEl.style.display = 'flex';
      if (footerEl) footerEl.style.display = 'none';
      itemsContainer.innerHTML = '';
      return;
    }

    if (emptyStateEl) emptyStateEl.style.display = 'none';
    if (footerEl) footerEl.style.display = 'block';

    // Render items
    itemsContainer.innerHTML = cartState.items
      .map(
        item => `
      <div class="cart-item-card" data-testid="cart-item-${item.item_id}" data-item-id="${item.item_id}">
        <img src="${item.image}" alt="${item.name}" class="cart-item-thumb" onerror="if (!this.dataset.fallbackTried) { this.dataset.fallbackTried = '1'; this.src = '/static/assets/products/' + '${item.product_id}' + '.jpg'; } else if (this.dataset.fallbackTried === '1') { this.dataset.fallbackTried = '2'; this.src = '/static/assets/' + '${item.product_id}' + '.svg'; }" />
        <div class="cart-item-details">
          <div class="cart-item-header">
            <h4 class="cart-item-title">${item.name}</h4>
            <button
              type="button"
              class="btn-remove-item"
              data-testid="remove-item-${item.item_id}"
              aria-label="Remove ${item.name} from cart"
              onclick="FrugalCart.removeItem('${item.item_id}')"
            >
              ✕
            </button>
          </div>
          <div class="cart-item-meta">
            <span class="item-size-tag">Size: <strong>${item.size}</strong></span>
            <span class="item-unit-price">₹${item.price.toLocaleString('en-IN')} each</span>
          </div>
          <div class="cart-item-actions">
            <div class="qty-stepper" role="group" aria-label="Quantity for ${item.name}">
              <button
                type="button"
                class="qty-btn"
                data-testid="qty-decrement-${item.item_id}"
                aria-label="Decrease quantity"
                onclick="FrugalCart.updateQuantity('${item.item_id}', ${item.quantity - 1})"
                ${item.quantity <= 1 ? 'disabled' : ''}
              >
                −
              </button>
              <span class="qty-value" data-testid="qty-value-${item.item_id}" aria-live="polite">
                ${item.quantity}
              </span>
              <button
                type="button"
                class="qty-btn"
                data-testid="qty-increment-${item.item_id}"
                aria-label="Increase quantity"
                onclick="FrugalCart.updateQuantity('${item.item_id}', ${item.quantity + 1})"
                ${item.quantity >= 10 ? 'disabled' : ''}
              >
                +
              </button>
            </div>
            <div class="cart-item-total" data-testid="cart-item-total-${item.item_id}">
              ₹${item.total.toLocaleString('en-IN')}
            </div>
          </div>
        </div>
      </div>
    `
      )
      .join('');

    // Summary calculations
    if (subtotalEl) subtotalEl.textContent = `₹${cartState.subtotal.toLocaleString('en-IN')}`;
    if (shippingEl) shippingEl.textContent = cartState.shipping === 0 ? 'FREE' : `₹${cartState.shipping}`;
    if (totalEl) totalEl.textContent = `₹${cartState.total.toLocaleString('en-IN')}`;
  }

  async function fetchCart() {
    try {
      const res = await fetch('/api/cart');
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      const validation = validateCartPayload(data, 'fetchCart');
      if (validation.valid) {
        lastValidCartState = data;
        getState().cart = data;
        hideCartError();
        renderCart(data);
      }
    } catch (err) {
      logDiagnostic('cart:fetch_error', { error: err.message });
    }
  }

  async function addItem(productId, size, quantity = 1) {
    logDiagnostic('cart:add_item_started', { productId, size, quantity });
    try {
      const res = await fetch('/api/cart/items', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ product_id: productId, size, quantity })
      });

      const data = await res.json();
      if (!res.ok) {
        throw new Error(data.detail || `Server returned error status ${res.status}`);
      }

      const validation = validateCartPayload(data, 'addItem');
      if (!validation.valid) {
        showCartError('Corrupted response received when adding item.', validation);
        logDiagnostic('cart:payload-corruption-rejected', { context: 'addItem', validation });
        return;
      }

      lastValidCartState = data;
      getState().cart = data;
      hideCartError();
      renderCart(data);
      openDrawer();

      logDiagnostic('cart:item_added_success', { productId, size, count: data.item_count });
      showToast(`Added ${size} to bag!`);
    } catch (err) {
      logDiagnostic('cart:add_item_failed', { error: err.message });
      showToast(`Could not add item: ${err.message}`, true);
    }
  }

  async function updateQuantity(itemId, newQty) {
    if (newQty < 1) {
      return removeItem(itemId);
    }
    logDiagnostic('cart:quantity_update_requested', { itemId, requestedQuantity: newQty });

    try {
      const res = await fetch(`/api/cart/items/${encodeURIComponent(itemId)}/quantity`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ quantity: newQty })
      });

      const rawText = await res.text();
      let data;
      try {
        data = JSON.parse(rawText);
      } catch (jsonErr) {
        throw new Error(`Invalid JSON received: ${rawText.slice(0, 50)}`);
      }

      logDiagnostic('cart:quantity_update_response_received', { status: res.status, rawPayload: data });

      // Defensive Verification: Inspect payload integrity
      const validation = validateCartPayload(data, 'updateQuantity');

      if (!validation.valid) {
        // SECURITY / INTEGRITY FALLBACK:
        // Do NOT update displayed UI with corrupt data. Preserve lastValidCartState.
        showCartError(
          'Corrupted cart data detected from network. Rollback engaged to protect transaction integrity.',
          validation
        );
        logDiagnostic('cart:payload-corruption-rejected', {
          itemId,
          attemptedQuantity: newQty,
          reason: validation.reason,
          retainedState: lastValidCartState
        });
        // Re-render cached valid state so user does not see corrupted numbers
        renderCart(lastValidCartState);
        return;
      }

      // Valid response
      lastValidCartState = data;
      getState().cart = data;
      hideCartError();
      renderCart(data);
      logDiagnostic('cart:quantity_update_success', { itemId, newQuantity: newQty });
    } catch (err) {
      logDiagnostic('cart:quantity_update_network_error', { error: err.message });
      showCartError(`Network error while updating quantity: ${err.message}`);
    }
  }

  async function removeItem(itemId) {
    logDiagnostic('cart:remove_item_requested', { itemId });
    try {
      const res = await fetch(`/api/cart/items/${encodeURIComponent(itemId)}`, {
        method: 'DELETE'
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || `HTTP ${res.status}`);

      const validation = validateCartPayload(data, 'removeItem');
      if (!validation.valid) {
        showCartError('Corrupted payload received on item removal', validation);
        return;
      }

      lastValidCartState = data;
      getState().cart = data;
      hideCartError();
      renderCart(data);
      logDiagnostic('cart:item_removed_success', { itemId });
      showToast('Item removed from cart');
    } catch (err) {
      logDiagnostic('cart:remove_item_error', { error: err.message });
      showToast(`Failed to remove item: ${err.message}`, true);
    }
  }

  async function reconcileCart() {
    logDiagnostic('cart:reconciliation_started', {
      action: 'Requesting authoritative state from trusted backend'
    });
    try {
      const res = await fetch('/api/cart');
      const data = await res.json();
      const validation = validateCartPayload(data, 'reconcileCart');
      if (validation.valid) {
        lastValidCartState = data;
        getState().cart = data;
        hideCartError();
        renderCart(data);
        logDiagnostic('cart:reconciliation_completed', { itemsCount: data.items.length });
        showToast('Cart state synchronized with server');
      } else {
        showCartError('Server authoritative state is currently inconsistent', validation);
      }
    } catch (err) {
      showCartError(`Reconciliation failed: ${err.message}`);
    }
  }

  function openDrawer() {
    const drawer = document.getElementById('cart-drawer-backdrop');
    if (drawer) {
      drawer.classList.add('open');
      drawer.setAttribute('aria-hidden', 'false');
      const closeBtn = document.getElementById('btn-close-cart');
      if (closeBtn) closeBtn.focus();
    }
  }

  function closeDrawer() {
    const drawer = document.getElementById('cart-drawer-backdrop');
    if (drawer) {
      drawer.classList.remove('open');
      drawer.setAttribute('aria-hidden', 'true');
    }
  }

  function showToast(message, isError = false) {
    const toast = document.getElementById('toast-announcer');
    if (!toast) return;

    toast.textContent = message;
    toast.className = `toast-banner ${isError ? 'toast-error' : 'toast-success'} visible`;
    setTimeout(() => {
      toast.classList.remove('visible');
    }, 2800);
  }

  window.FrugalCart = {
    fetchCart,
    addItem,
    updateQuantity,
    removeItem,
    reconcileCart,
    openDrawer,
    closeDrawer,
    showToast,
    getLastValidState: () => ({ ...lastValidCartState })
  };
})();
