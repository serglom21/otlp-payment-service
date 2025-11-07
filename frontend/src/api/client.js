/**
 * API Client - COMPLETE IMPLEMENTATION
 * =====================================
 * 
 * This handles all API calls to the Gateway service.
 * The Sentry SDK will automatically add these headers to requests:
 * - sentry-trace header (Sentry's tracing)
 * - baggage header (Dynamic sampling context)
 * - traceparent header (W3C Trace Context - because propagateTraceparent: true)
 * 
 * This enables distributed tracing from frontend to backend!
 */

import * as Sentry from '@sentry/react'

const API_BASE_URL = import.meta.env.VITE_GATEWAY_URL || 'http://localhost:5001'

/**
 * Generic fetch wrapper with error handling
 * Sentry automatically instruments fetch calls and adds trace headers
 */
async function apiCall(endpoint, options = {}) {
  const url = `${API_BASE_URL}${endpoint}`
  
  console.log(`[API] ${options.method || 'GET'} ${url}`)
  
  try {
    const response = await fetch(url, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...options.headers,
      },
    })

    const data = await response.json()

    if (!response.ok) {
      const error = new Error(data.error || `API call failed: ${response.statusText}`)
      error.response = data
      error.status = response.status
      throw error
    }

    return data
  } catch (error) {
    // Capture API errors in Sentry
    Sentry.captureException(error, {
      tags: {
        api_endpoint: endpoint,
        api_method: options.method || 'GET',
      },
    })
    throw error
  }
}

/**
 * Get all products
 * Creates distributed trace: Frontend → Gateway → Products
 */
export async function getProducts() {
  return apiCall('/api/products')
}

/**
 * Get a specific product by ID
 */
export async function getProduct(productId) {
  return apiCall(`/api/products/${productId}`)
}

/**
 * Search products by query
 */
export async function searchProducts(query) {
  return apiCall(`/api/products/search?q=${encodeURIComponent(query)}`)
}

/**
 * Complete checkout
 * Creates distributed trace: Frontend → Gateway → Products → Payments
 * 
 * This is THE STAR of the demo - creates a trace across all 4 services!
 * 
 * @param {Object} checkoutData
 * @param {string} checkoutData.user_id - User identifier
 * @param {Array} checkoutData.items - Array of {product_id, quantity}
 * @param {string} checkoutData.payment_method - Payment method
 */
export async function checkout(checkoutData) {
  // Add Sentry user context
  if (checkoutData.user_id) {
    Sentry.setUser({ id: checkoutData.user_id })
  }
  
  // Add breadcrumb for the checkout attempt
  Sentry.addBreadcrumb({
    category: 'checkout',
    message: 'User initiated checkout',
    level: 'info',
    data: {
      items_count: checkoutData.items.length,
      payment_method: checkoutData.payment_method,
    },
  })
  
  return apiCall('/api/checkout', {
    method: 'POST',
    body: JSON.stringify(checkoutData),
  })
}

/**
 * Test slow endpoint (for performance monitoring demo)
 */
export async function testSlowEndpoint(delay = 3) {
  return apiCall(`/api/slow?delay=${delay}`)
}

/**
 * Trigger error (for error tracking demo)
 */
export async function triggerError() {
  return apiCall('/api/error')
}

export default {
  getProducts,
  getProduct,
  searchProducts,
  checkout,
  testSlowEndpoint,
  triggerError,
}



