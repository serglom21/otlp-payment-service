/**
 * Main App Component - COMPLETE IMPLEMENTATION
 * =============================================
 * 
 * E-Commerce demo showcasing distributed tracing with:
 * - Frontend: Sentry Browser SDK with propagateTraceparent
 * - Gateway: Sentry SDK + OpenTelemetry (hybrid)
 * - Products: Pure OpenTelemetry with OTLP export to Sentry
 * - Payments: Native Sentry SDK
 */

import { useState } from 'react'
import * as Sentry from '@sentry/react'
import ProductList from './components/ProductList'
import Cart from './components/Cart'
import Checkout from './components/Checkout'
import SuccessModal from './components/SuccessModal'
import './App.css'

// Direct API URLs for testing trace propagation
const GATEWAY_URL = 'http://localhost:5001'
const PRODUCTS_DIRECT_URL = 'http://localhost:5002' // Direct to Products (bypass Gateway)

function App() {
  // Cart state
  const [cartItems, setCartItems] = useState([])
  
  // Checkout flow state
  const [isCheckingOut, setIsCheckingOut] = useState(false)
  const [checkoutResult, setCheckoutResult] = useState(null)

  // Add product to cart
  const handleAddToCart = (product) => {
    const productId = product.product_id
    const existingItem = cartItems.find(item => item.product_id === productId)
    
    if (existingItem) {
      // Increment quantity if already in cart
      setCartItems(cartItems.map(item =>
        item.product_id === productId
          ? { ...item, quantity: Math.min(item.quantity + 1, product.stock) }
          : item
      ))
    } else {
      // Add new item to cart
      setCartItems([...cartItems, { ...product, quantity: 1 }])
    }

    // Add breadcrumb for Sentry
    Sentry.addBreadcrumb({
      category: 'cart',
      message: `Added ${product.name} to cart`,
      level: 'info',
    })

    console.log('✅ Added to cart:', product.name)
  }

  // Update item quantity in cart
  const handleUpdateQuantity = (productId, newQuantity) => {
    if (newQuantity <= 0) {
      handleRemoveFromCart(productId)
      return
    }

    setCartItems(cartItems.map(item =>
      item.product_id === productId
        ? { ...item, quantity: newQuantity }
        : item
    ))
  }

  // Remove item from cart
  const handleRemoveFromCart = (productId) => {
    const removedItem = cartItems.find(item => item.product_id === productId)
    setCartItems(cartItems.filter(item => item.product_id !== productId))

    Sentry.addBreadcrumb({
      category: 'cart',
      message: `Removed ${removedItem?.name} from cart`,
      level: 'info',
    })
  }

  // Start checkout flow
  const handleStartCheckout = () => {
    setIsCheckingOut(true)
    
    Sentry.addBreadcrumb({
      category: 'checkout',
      message: 'Started checkout flow',
      level: 'info',
    })
  }

  // Cancel checkout
  const handleCancelCheckout = () => {
    setIsCheckingOut(false)
  }

  // Checkout success
  const handleCheckoutSuccess = (result) => {
    setCheckoutResult(result)
    setIsCheckingOut(false)
    setCartItems([]) // Clear cart after successful checkout

    console.log('🎉 Checkout completed! Check Sentry for the distributed trace.')
  }

  // Close success modal
  const handleCloseSuccessModal = () => {
    setCheckoutResult(null)
  }

  // Test function: Direct call to Products service (bypass Gateway)
  const testDirectProductsCall = async () => {
    console.log('🧪 Testing direct Frontend → Products trace propagation...')
    console.log('⚠️  Note: Creating truly isolated trace requires opening in new tab/window')
    console.log('📋 This test will show distributed tracing but may include other page spans')
    
    // Create a new span for the test
    // Note: Browser page context means trace may include pageload spans
    await Sentry.startSpan(
      {
        name: 'Direct Frontend → Products Test',
        op: 'test.direct_products',
        forceTransaction: true,
        attributes: {
          'test.type': 'direct_otlp',
          'test.target': 'products-service',
        },
      },
      async (span) => {
        Sentry.addBreadcrumb({
          category: 'test',
          message: 'Direct Products service test initiated',
          level: 'info',
        })
        
        try {
          // Make the HTTP request - Sentry automatically:
          // 1. Creates a child span for the HTTP request
          // 2. Adds traceparent and sentry-trace headers
          // 3. Propagates the trace context to Products service
          const response = await fetch(`${PRODUCTS_DIRECT_URL}/api/products`, {
            method: 'GET',
            headers: {
              'Content-Type': 'application/json',
            },
          })
          
          const data = await response.json()
          console.log('✅ Direct Products call successful!', data)
          
          // Get the trace ID from the current span
          const traceId = span.spanContext().traceId
          console.log('📊 Trace ID:', traceId)
          console.log('🔗 View in Sentry:', `https://snout-and-about.sentry.io/explore/traces/trace/${traceId}`)
          
          alert(`✅ Direct Products Call Success!\n\n📊 Trace ID: ${traceId}\n\nProducts returned ${data.products?.length || 0} items\n\n🎯 Check Sentry to see distributed trace:\nFrontend → Products (OTLP)\n\nNote: Trace may include pageload spans due to browser context`)
          
        } catch (error) {
          console.error('❌ Direct Products call failed:', error)
          span.setStatus({ code: 2, message: error.message }) // 2 = ERROR
          Sentry.captureException(error)
          alert('❌ Failed to call Products directly. Check console and ensure Products service is running.')
        }
      }
    )
  }

  return (
    <div className="App">
      <header className="app-header">
        <h1>🛒 Sentry OTLP Demo</h1>
        <p className="subtitle">E-Commerce Store with Distributed Tracing</p>
        
        <div className="info-banner">
          <h3>📊 What This Demo Shows</h3>
          <p>
            This demonstrates <code>propagateTraceparent: true</code> with W3C Trace Context propagation
          </p>
          <p className="trace-flow">
            <strong>Trace Flow:</strong> Frontend → Gateway → Products → Payments
          </p>
        </div>
        
        {/* Test button for direct Products call */}
        <div style={{ marginTop: '15px', marginBottom: '10px' }}>
          <button 
            onClick={testDirectProductsCall}
            style={{
              padding: '10px 20px',
              backgroundColor: '#7b68ee',
              color: 'white',
              border: 'none',
              borderRadius: '6px',
              cursor: 'pointer',
              fontSize: '14px',
              fontWeight: 'bold',
              boxShadow: '0 2px 4px rgba(0,0,0,0.2)',
            }}
            onMouseOver={(e) => e.target.style.backgroundColor = '#6a5acd'}
            onMouseOut={(e) => e.target.style.backgroundColor = '#7b68ee'}
          >
            🧪 Test Direct Frontend → Products (OTLP)
          </button>
          <p style={{ fontSize: '12px', marginTop: '8px', opacity: 0.9, maxWidth: '600px', margin: '8px auto 0' }}>
            Bypasses Gateway to test if Frontend can propagate traces directly to pure OTLP service
          </p>
        </div>
      </header>

      <main className="app-main">
        {isCheckingOut ? (
          <Checkout
            cartItems={cartItems}
            onSuccess={handleCheckoutSuccess}
            onCancel={handleCancelCheckout}
          />
        ) : (
          <>
            <ProductList onAddToCart={handleAddToCart} />
            
            <Cart
              items={cartItems}
              onUpdateQuantity={handleUpdateQuantity}
              onRemoveItem={handleRemoveFromCart}
              onCheckout={handleStartCheckout}
            />
          </>
        )}
      </main>

      <footer className="app-footer">
        <div className="architecture">
          <h4>🏗️ Architecture</h4>
          <div className="services">
            <span className="service">Frontend: Sentry Browser SDK</span>
            <span className="separator">→</span>
            <span className="service">Gateway: Sentry+OTel</span>
            <span className="separator">→</span>
            <span className="service">Products: Pure OTLP</span>
            <span className="separator">→</span>
            <span className="service">Payments: Native Sentry</span>
          </div>
        </div>
      </footer>

      {/* Success Modal */}
      {checkoutResult && (
        <SuccessModal
          result={checkoutResult}
          onClose={handleCloseSuccessModal}
        />
      )}
    </div>
  )
}

export default App



