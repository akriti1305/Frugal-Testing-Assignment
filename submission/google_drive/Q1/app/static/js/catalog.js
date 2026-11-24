/**
 * FrugalMart Product Catalog Module
 * Manages dynamic skeleton rendering, asynchronous product catalog retrieval,
 * controlled structural drift simulation, and semantic size selection.
 */

(function () {
  'use strict';

  const { logDiagnostic, emit, getState } = window.FrugalState;

  const catalogContainerId = 'product-catalog-container';

  function renderSkeletons(count = 8) {
    const container = document.getElementById(catalogContainerId);
    if (!container) return;

    // Accessibility constraint: set aria-busy="true" during loading state
    container.setAttribute('aria-busy', 'true');
    container.setAttribute('aria-live', 'polite');
    logDiagnostic('skeleton:displayed', { count, ariaBusy: true });

    let skeletonHtml = '';
    for (let i = 0; i < count; i++) {
      skeletonHtml += `
        <article class="product-card skeleton-card" data-testid="product-skeleton" aria-hidden="true">
          <div class="skeleton-image skeleton-shimmer"></div>
          <div class="skeleton-body">
            <div class="skeleton-line skeleton-tag skeleton-shimmer"></div>
            <div class="skeleton-line skeleton-title skeleton-shimmer"></div>
            <div class="skeleton-line skeleton-subtitle skeleton-shimmer"></div>
            <div class="skeleton-line skeleton-price skeleton-shimmer"></div>
            <div class="skeleton-sizes">
              <span class="skeleton-size-pill skeleton-shimmer"></span>
              <span class="skeleton-size-pill skeleton-shimmer"></span>
              <span class="skeleton-size-pill skeleton-shimmer"></span>
              <span class="skeleton-size-pill skeleton-shimmer"></span>
            </div>
            <div class="skeleton-line skeleton-btn skeleton-shimmer"></div>
          </div>
        </article>
      `;
    }
    container.innerHTML = skeletonHtml;
  }

  function createProductCardElement(product, index, isFirstCardReplacement = false) {
    const card = document.createElement('article');
    card.className = 'product-card';
    card.id = `product-card-${product.id}`;
    card.setAttribute('data-testid', `product-card-${product.id}`);
    card.setAttribute('data-product-id', product.id);
    card.setAttribute('data-index', String(index));
    card.setAttribute('role', 'article');
    card.setAttribute('aria-labelledby', `title-${product.id}`);

    const selectedSize = getState().selectedSizes[product.id] || 'M';
    getState().selectedSizes[product.id] = selectedSize;

    const isFirst = index === 0;

    card.innerHTML = `
      <div class="card-media">
        ${product.tag ? `<span class="badge-tag">${product.tag}</span>` : ''}
        <img
          src="${product.image}"
          alt="${product.name} - ${product.category}"
          class="product-image"
          loading="lazy"
          onerror="if (!this.dataset.fallbackTried) { this.dataset.fallbackTried = '1'; this.src = '/static/assets/products/' + '${product.id}' + '.jpg'; } else if (this.dataset.fallbackTried === '1') { this.dataset.fallbackTried = '2'; this.src = '/static/assets/' + '${product.id}' + '.svg'; }"
        />
      </div>
      <div class="card-content">
        <div class="product-meta">
          <span class="product-category">${product.category}</span>
          <span class="product-rating" aria-label="${product.rating} out of 5 stars">
            ★ ${product.rating.toFixed(1)} <small>(${product.review_count})</small>
          </span>
        </div>
        <h3 id="title-${product.id}" class="product-title">${product.name}</h3>
        <div class="product-pricing">
          <span class="currency">₹</span>
          <span class="price-amount" data-testid="product-price-${product.id}">${product.price.toLocaleString('en-IN')}</span>
          <span class="tax-inclusive">Inclusive of all taxes</span>
        </div>

        <div class="size-section">
          <div class="size-header">
            <span class="size-label">Select Size</span>
            <span class="selected-size-preview" id="preview-size-${product.id}">Size: ${selectedSize}</span>
          </div>
          <div
            class="size-selector-group"
            id="size-group-${product.id}"
            role="radiogroup"
            aria-label="Available sizes for ${product.name}"
            ${isFirst ? 'data-testid="size-selector-first"' : ''}
          >
            ${product.sizes
              .map(
                size => `
              <button
                type="button"
                role="radio"
                class="size-pill ${size === selectedSize ? 'active' : ''}"
                data-size="${size}"
                data-product-id="${product.id}"
                data-testid="size-btn-${product.id}-${size}"
                aria-checked="${size === selectedSize ? 'true' : 'false'}"
                aria-label="Select size ${size}"
              >
                ${size}
              </button>
            `
              )
              .join('')}
          </div>
        </div>

        <button
          type="button"
          class="btn-add-to-cart"
          id="btn-add-${product.id}"
          data-testid="add-to-cart-btn-${product.id}"
          data-product-id="${product.id}"
          aria-label="Add ${product.name} to bag"
        >
          <span class="btn-icon">🛍️</span>
          <span class="btn-text">Add to Cart</span>
        </button>
      </div>
    `;

    return card;
  }

  function attachCardListeners(card, product, index) {
    // Size button clicks
    const sizeButtons = card.querySelectorAll('.size-pill');
    sizeButtons.forEach(btn => {
      btn.addEventListener('click', e => {
        e.stopPropagation();
        const chosenSize = btn.getAttribute('data-size');
        getState().selectedSizes[product.id] = chosenSize;

        sizeButtons.forEach(b => {
          const isSelected = b.getAttribute('data-size') === chosenSize;
          b.classList.toggle('active', isSelected);
          b.setAttribute('aria-checked', isSelected ? 'true' : 'false');
        });

        const previewEl = card.querySelector(`#preview-size-${product.id}`);
        if (previewEl) previewEl.textContent = `Size: ${chosenSize}`;

        logDiagnostic('catalog:size_selected', {
          productId: product.id,
          size: chosenSize,
          index: index,
          isFirst: index === 0
        });
      });
    });

    // Add to Cart button
    const addBtn = card.querySelector('.btn-add-to-cart');
    if (addBtn) {
      addBtn.addEventListener('click', e => {
        e.preventDefault();
        const currentSize = getState().selectedSizes[product.id] || 'M';
        logDiagnostic('catalog:add_to_cart_clicked', {
          productId: product.id,
          size: currentSize
        });
        if (window.FrugalCart) {
          window.FrugalCart.addItem(product.id, currentSize, 1);
        }
      });
    }
  }

  async function loadProducts(categoryFilter = null) {
    const container = document.getElementById(catalogContainerId);
    if (!container) return;

    renderSkeletons(8);
    logDiagnostic('product:request_started', { category: categoryFilter || 'all' });

    try {
      const url = categoryFilter && categoryFilter !== 'all'
        ? `/api/products?category=${encodeURIComponent(categoryFilter)}`
        : '/api/products';

      const response = await fetch(url);
      if (!response.ok) {
        throw new Error(`Failed to fetch products: ${response.status} ${response.statusText}`);
      }

      const products = await response.json();
      getState().products = products;
      logDiagnostic('product:response_received', { count: products.length });

      // Clean container & remove skeleton
      container.innerHTML = '';
      container.setAttribute('aria-busy', 'false');
      logDiagnostic('skeleton:removed', { ariaBusy: false });

      // Render cards
      products.forEach((product, idx) => {
        const cardEl = createProductCardElement(product, idx);
        attachCardListeners(cardEl, product, idx);
        container.appendChild(cardEl);
      });

      logDiagnostic('product:rendering_completed', {
        renderedCount: products.length,
        driftModeActive: getState().testMode.structuralDrift
      });

      // -----------------------------------------------------------------------
      // Controlled Structural Drift Simulation (The Flakiness Trap for Q1)
      // -----------------------------------------------------------------------
      if (getState().testMode.structuralDrift && products.length > 0) {
        simulateStructuralDrift(products[0]);
      }

      emit('catalog_loaded', { products });
    } catch (err) {
      container.setAttribute('aria-busy', 'false');
      container.innerHTML = `
        <div class="catalog-error" role="alert" data-testid="catalog-error-state">
          <p>Failed to load products. Please check server connectivity.</p>
          <button type="button" class="btn-retry" onclick="FrugalCatalog.loadProducts()">Retry</button>
        </div>
      `;
      logDiagnostic('catalog:load_error', { error: err.message });
    }
  }

  /**
   * Controlled reproducible structural drift scenario:
   * Simulates asynchronous hydration/re-render where the first product's
   * size selector node is detached and replaced with an identical fresh node
   * ~40ms after skeleton removal.
   */
  function simulateStructuralDrift(firstProduct) {
    const urlParams = new URLSearchParams(window.location.search);
    const paramDelay = urlParams.get('driftDelay');
    const driftDelayMs = paramDelay
      ? parseInt(paramDelay, 10)
      : (window.__OVERRIDE_DRIFT_DELAY__ !== undefined ? window.__OVERRIDE_DRIFT_DELAY__ : 100);

    logDiagnostic('drift:scheduled', {
      target: firstProduct.id,
      driftDelayMs: driftDelayMs,
      description: 'First item DOM nodes will be rehydrated/replaced shortly after initial mount'
    });

    setTimeout(() => {
      const container = document.getElementById(catalogContainerId);
      if (!container) return;

      const oldCard = container.querySelector(`[data-product-id="${firstProduct.id}"]`);
      if (!oldCard) return;

      logDiagnostic('drift:re-render_started', {
        target: firstProduct.id,
        action: 'Detaching previous DOM node and replacing with newly mounted component'
      });

      // Construct fresh element (simulating virtual DOM reconcile or MFE lifecycle reload)
      const freshCard = createProductCardElement(firstProduct, 0, true);
      attachCardListeners(freshCard, firstProduct, 0);

      // DOM replacement operation causes old references to become stale
      oldCard.replaceWith(freshCard);

      logDiagnostic('drift:re-render_completed', {
        target: firstProduct.id,
        timestamp: new Date().toISOString()
      });
    }, driftDelayMs);
  }

  window.FrugalCatalog = {
    loadProducts,
    renderSkeletons,
    simulateStructuralDrift
  };
})();

