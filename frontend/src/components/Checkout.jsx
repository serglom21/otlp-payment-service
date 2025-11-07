/**
 * Checkout Component
 * ==================
 * 
 * Handles checkout form and submission.
 * Creates the STAR distributed trace across all 4 services:
 * Frontend → Gateway → Products → Payments
 */

import { useState } from 'react'
import * as Sentry from '@sentry/react'
import { checkout } from '../api/client'
import './Checkout.css'

export default function Checkout({ cartItems, onSuccess, onCancel }) {
  const [formData, setFormData] = useState({
    userId: `user_${Math.random().toString(36).substr(2, 9)}`,
    email: '',
    paymentMethod: 'credit_card',
  })
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  const totalPrice = cartItems.reduce((sum, item) => sum + (item.price * item.quantity), 0)

  const handleSubmit = async (e) => {
    e.preventDefault()

    // Start a Sentry transaction for the checkout flow
    const transaction = Sentry.startTransaction({
      name: 'Checkout Flow',
      op: 'checkout',
      data: {
        items_count: cartItems.length,
        total_price: totalPrice,
      },
    })

    // Set user context in Sentry
    Sentry.setUser({
      id: formData.userId,
      email: formData.email,
    })

    try {
      setLoading(true)
      setError(null)

      // Prepare checkout data
      const checkoutData = {
        user_id: formData.userId,
        items: cartItems.map(item => ({
          product_id: item.product_id,
          quantity: item.quantity,
        })),
        payment_method: formData.paymentMethod,
      }

      console.log('🚀 Starting checkout - this will create a trace across all services!')
      
      // This is the STAR of the demo!
      // Creates distributed trace: Frontend → Gateway → Products → Payments
      const result = await checkout(checkoutData)

      console.log('✅ Checkout successful:', result)

      // Add success breadcrumb
      Sentry.addBreadcrumb({
        category: 'checkout',
        message: 'Checkout completed successfully',
        level: 'info',
        data: {
          order_id: result.order_id,
          trace_id: result.trace_id,
        },
      })

      transaction.setStatus('ok')
      transaction.finish()

      // Show success state
      onSuccess(result)

    } catch (err) {
      console.error('❌ Checkout failed:', err)
      setError(err.message)
      
      transaction.setStatus('internal_error')
      transaction.finish()

      // Capture error with additional context
      Sentry.captureException(err, {
        tags: {
          checkout_step: 'submission',
          payment_method: formData.paymentMethod,
        },
        contexts: {
          checkout: {
            items: cartItems.map(i => ({ product_id: i.product_id, quantity: i.quantity })),
            total: totalPrice,
          },
        },
      })
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="checkout">
      <h2>💳 Checkout</h2>
      
      <div className="checkout-info">
        <h3>📊 What happens when you checkout?</h3>
        <p>This creates a distributed trace across <strong>all 4 services</strong>:</p>
        <ol className="trace-flow">
          <li><strong>Frontend</strong> (Sentry SDK) → Sends traceparent header</li>
          <li><strong>Gateway</strong> (Sentry + OTel) → Receives & continues trace</li>
          <li><strong>Products</strong> (Pure OTLP) → Continues trace via W3C headers</li>
          <li><strong>Payments</strong> (Native Sentry) → Completes the trace</li>
        </ol>
        <p className="highlight">
          ✨ All spans unified in a single trace view in Sentry!
        </p>
      </div>

      <form onSubmit={handleSubmit} className="checkout-form">
        <div className="form-group">
          <label htmlFor="userId">User ID (auto-generated)</label>
          <input
            type="text"
            id="userId"
            value={formData.userId}
            onChange={(e) => setFormData({ ...formData, userId: e.target.value })}
            required
            disabled
          />
        </div>

        <div className="form-group">
          <label htmlFor="email">Email</label>
          <input
            type="email"
            id="email"
            placeholder="your@email.com"
            value={formData.email}
            onChange={(e) => setFormData({ ...formData, email: e.target.value })}
            required
          />
        </div>

        <div className="form-group">
          <label htmlFor="paymentMethod">Payment Method</label>
          <select
            id="paymentMethod"
            value={formData.paymentMethod}
            onChange={(e) => setFormData({ ...formData, paymentMethod: e.target.value })}
            required
          >
            <option value="credit_card">Credit Card</option>
            <option value="paypal">PayPal</option>
            <option value="apple_pay">Apple Pay</option>
          </select>
        </div>

        <div className="order-summary">
          <h3>Order Summary</h3>
          {cartItems.map(item => (
            <div key={item.product_id} className="summary-item">
              <span>{item.name} × {item.quantity}</span>
              <span>${(item.price * item.quantity).toFixed(2)}</span>
            </div>
          ))}
          <div className="summary-total">
            <strong>Total:</strong>
            <strong>${totalPrice.toFixed(2)}</strong>
          </div>
        </div>

        {error && (
          <div className="error-message">
            ❌ {error}
          </div>
        )}

        <div className="form-actions">
          <button type="button" onClick={onCancel} className="cancel-btn" disabled={loading}>
            Cancel
          </button>
          <button type="submit" className="submit-btn" disabled={loading}>
            {loading ? '⏳ Processing...' : '🚀 Complete Checkout'}
          </button>
        </div>
      </form>
    </div>
  )
}

