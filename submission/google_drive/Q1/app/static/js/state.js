/**
 * FrugalMart Application State & Telemetry Bus
 * Simulates micro-frontend inter-module communication, reactive state dispatch,
 * and structured diagnostic event logging for test verification.
 */

(function () {
  'use strict';

  // Global diagnostics registry for browser console & Playwright test inspection
  window.__FRUGAL_DIAGNOSTICS__ = window.__FRUGAL_DIAGNOSTICS__ || [];

  // Central reactive state object
  window.__FRUGAL_MART_STATE__ = {
    products: [],
    cart: {
      items: [],
      subtotal: 0,
      shipping: 0,
      discount: 0,
      total: 0,
      item_count: 0
    },
    selectedSizes: {}, // { [productId]: size }
    activeCategory: 'all',
    searchQuery: '',
    loading: false,
    testMode: {
      structuralDrift: false // Enabled via ?drift=true or UI toggle
    }
  };

  const listeners = {};

  function logDiagnostic(eventName, details = {}) {
    const record = {
      timestamp: new Date().toISOString(),
      epoch: performance.now(),
      event: eventName,
      details: details
    };
    window.__FRUGAL_DIAGNOSTICS__.push(record);
    // Keep bounded history (last 500 records) to prevent memory leaks
    if (window.__FRUGAL_DIAGNOSTICS__.length > 500) {
      window.__FRUGAL_DIAGNOSTICS__.shift();
    }
    const color = eventName.includes('error') || eventName.includes('rejected')
      ? '#ef4444'
      : eventName.includes('drift')
      ? '#f59e0b'
      : '#10b981';
    console.log(
      `%c[FrugalMart Telemetry] ${eventName}`,
      `color: ${color}; font-weight: bold;`,
      details
    );
  }

  function subscribe(eventName, callback) {
    if (!listeners[eventName]) {
      listeners[eventName] = [];
    }
    listeners[eventName].push(callback);
    return () => {
      listeners[eventName] = listeners[eventName].filter(cb => cb !== callback);
    };
  }

  function emit(eventName, data) {
    logDiagnostic(`state:${eventName}`, data);
    if (listeners[eventName]) {
      listeners[eventName].forEach(cb => {
        try {
          cb(data);
        } catch (err) {
          console.error(`Error in listener for ${eventName}:`, err);
        }
      });
    }
  }

  // Export state API
  window.FrugalState = {
    getState: () => window.__FRUGAL_MART_STATE__,
    logDiagnostic,
    subscribe,
    emit
  };
})();
