/**
 * ProductList Component
 * =====================
 * 
 * Displays products fetched from the Gateway service.
 * Demonstrates distributed tracing: Frontend → Gateway → Products
 */

import { useState, useEffect } from 'react'
import * as Sentry from '@sentry/react'
import { getProducts } from '../api/client'
import './ProductList.css'

export default function ProductList({ onAddToCart }) {
  const [products, setProducts] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    loadProducts()
  }, [])

  async function loadProducts() {
    try {
      setLoading(true)
      setError(null)
      
      // Sentry automatically instruments this API call
      const data = await getProducts()
      
      setProducts(data.products || [])
      
      // Add breadcrumb for successful load
      Sentry.addBreadcrumb({
        category: 'products',
        message: `Loaded ${data.products?.length || 0} products`,
        level: 'info',
      })
    } catch (err) {
      console.error('Failed to load products:', err)
      setError(err.message)
      
      // Error is already captured in apiCall, but we can add context
      Sentry.setContext('products', {
        action: 'load',
        error: err.message,
      })
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="product-list">
        <h2>🛍️ Products</h2>
        <div className="loading">Loading products...</div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="product-list">
        <h2>🛍️ Products</h2>
        <div className="error">
          ❌ Error: {error}
          <button onClick={loadProducts} style={{ marginLeft: '10px' }}>
            Retry
          </button>
        </div>
      </div>
    )
  }

  return (
    <div className="product-list">
      <h2>🛍️ Products</h2>
      <p className="trace-info">
        💡 This fetch creates a distributed trace: <strong>Frontend → Gateway → Products</strong>
      </p>
      
      <div className="products-grid">
        {products.map((product) => (
          <div key={product.product_id} className="product-card">
            <h3>{product.name}</h3>
            <p className="description">{product.description}</p>
            <div className="product-footer">
              <span className="price">${product.price}</span>
              <span className={`stock ${product.stock > 0 ? 'in-stock' : 'out-of-stock'}`}>
                {product.stock > 0 ? `${product.stock} in stock` : 'Out of stock'}
              </span>
            </div>
            <button
              onClick={() => onAddToCart(product)}
              disabled={product.stock === 0}
              className="add-to-cart-btn"
            >
              {product.stock > 0 ? 'Add to Cart' : 'Out of Stock'}
            </button>
          </div>
        ))}
      </div>
    </div>
  )
}

