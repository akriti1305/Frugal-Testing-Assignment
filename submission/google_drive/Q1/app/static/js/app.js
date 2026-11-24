/**
 * FrugalMart Application Orchestrator
 * Bootstraps frontend modules, binds navigation and search controls,
 * initializes test mode configurations, and wires cross-component interactions.
 */

(function () {
  'use strict';

  const { getState, logDiagnostic } = window.FrugalState;

  document.addEventListener('DOMContentLoaded', () => {
    logDiagnostic('app:initialized', {
      userAgent: navigator.userAgent,
      url: window.location.href
    });

    // 1. Parse URL Parameters for Test Automation Mode
    const urlParams = new URLSearchParams(window.location.search);
    const driftParam = urlParams.get('drift');
    if (driftParam === 'true' || driftParam === '1') {
      getState().testMode.structuralDrift = true;
    }

    const testModePill = document.getElementById('test-mode-drift-pill');
    if (testModePill) {
      updateDriftPillUI(testModePill);
      testModePill.addEventListener('click', () => {
        getState().testMode.structuralDrift = !getState().testMode.structuralDrift;
        updateDriftPillUI(testModePill);
        logDiagnostic('test_mode:drift_toggled', {
          structuralDrift: getState().testMode.structuralDrift
        });
      });
    }

    // 2. Bind Cart Drawer Triggers
    const cartToggleBtn = document.getElementById('btn-cart-toggle');
    const closeCartBtn = document.getElementById('btn-close-cart');
    const backdrop = document.getElementById('cart-drawer-backdrop');

    if (cartToggleBtn) {
      cartToggleBtn.addEventListener('click', () => window.FrugalCart.openDrawer());
    }
    if (closeCartBtn) {
      closeCartBtn.addEventListener('click', () => window.FrugalCart.closeDrawer());
    }
    if (backdrop) {
      backdrop.addEventListener('click', e => {
        if (e.target === backdrop) {
          window.FrugalCart.closeDrawer();
        }
      });
    }

    // 3. Bind Category Filters
    const categoryButtons = document.querySelectorAll('.cat-pill');
    categoryButtons.forEach(btn => {
      btn.addEventListener('click', () => {
        const cat = btn.getAttribute('data-category');
        categoryButtons.forEach(b => b.classList.toggle('active', b === btn));
        getState().activeCategory = cat;
        window.FrugalCatalog.loadProducts(cat);
      });
    });

    // 4. Bind Search Input
    const searchInput = document.getElementById('search-products');
    if (searchInput) {
      let debounceTimer = null;
      searchInput.addEventListener('input', e => {
        clearTimeout(debounceTimer);
        debounceTimer = setTimeout(() => {
          const query = e.target.value.toLowerCase().trim();
          getState().searchQuery = query;
          filterRenderedProducts(query);
        }, 200);
      });
    }

    // 5. Initial Data Load
    window.FrugalCatalog.loadProducts();
    window.FrugalCart.fetchCart();
  });

  function updateDriftPillUI(pill) {
    const isDrift = getState().testMode.structuralDrift;
    pill.classList.toggle('drift-active', isDrift);
    pill.setAttribute('aria-pressed', isDrift ? 'true' : 'false');
    const label = pill.querySelector('.pill-status');
    if (label) {
      label.textContent = isDrift ? 'DRIFT: ON (Q1 Mode)' : 'DRIFT: OFF';
    }
  }

  function filterRenderedProducts(query) {
    const cards = document.querySelectorAll('.product-card:not(.skeleton-card)');
    let matchCount = 0;
    cards.forEach(card => {
      const title = (card.querySelector('.product-title')?.textContent || '').toLowerCase();
      const cat = (card.querySelector('.product-category')?.textContent || '').toLowerCase();
      const matches = !query || title.includes(query) || cat.includes(query);
      card.style.display = matches ? 'flex' : 'none';
      if (matches) matchCount++;
    });

    const emptySearch = document.getElementById('catalog-empty-search');
    if (emptySearch) {
      emptySearch.style.display = matchCount === 0 ? 'block' : 'none';
    }
  }
})();
