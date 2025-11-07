/**
 * Cart Component
 * ==============
 * 
 * Manages shopping cart state and displays cart items.
 * Prepares for checkout flow that will create the full distributed trace.
 */

import * as Sentry from '@sentry/react'
import './Cart.css'

export default function Cart({ items, onUpdateQuantity, onRemoveItem, onCheckout }) {
  const totalItems = items.reduce((sum, item) => sum + item.quantity, 0)
  const totalPrice = items.reduce((sum, item) => sum + (item.price * item.quantity), 0)

  const handleCheckout = () => {
    // Add breadcrumb before checkout
    Sentry.addBreadcrumb({
      category: 'cart',
      message: 'User clicked checkout',
      level: 'info',
      data: {
        items_count: items.length,
        total_quantity: totalItems,
        total_price: totalPrice,
      },
    })

    onCheckout()
  }

  if (items.length === 0) {
    return (
      <div className="cart">
        <h2>🛒 Shopping Cart</h2>
        <div className="empty-cart">
          <p>Your cart is empty</p>
          <p className="hint">Add some products to get started!</p>
        </div>
      </div>
    )
  }

  return (
    <div className="cart">
      <h2>🛒 Shopping Cart</h2>
      
      <div className="cart-items">
        {items.map((item) => (
          <div key={item.product_id} className="cart-item">
            <div className="item-info">
              <h4>{item.name}</h4>
              <p className="item-price">${item.price} each</p>
            </div>
            
            <div className="item-controls">
              <div className="quantity-controls">
                <button
                  onClick={() => onUpdateQuantity(item.product_id, item.quantity - 1)}
                  disabled={item.quantity <= 1}
                  className="qty-btn"
                >
                  −
                </button>
                <span className="quantity">{item.quantity}</span>
                <button
                  onClick={() => onUpdateQuantity(item.product_id, item.quantity + 1)}
                  disabled={item.quantity >= item.stock}
                  className="qty-btn"
                >
                  +
                </button>
              </div>
              
              <div className="item-total">
                ${(item.price * item.quantity).toFixed(2)}
              </div>
              
              <button
                onClick={() => onRemoveItem(item.product_id)}
                className="remove-btn"
                title="Remove from cart"
              >
                🗑️
              </button>
            </div>
          </div>
        ))}
      </div>

      <div className="cart-summary">
        <div className="summary-row">
          <span>Total Items:</span>
          <strong>{totalItems}</strong>
        </div>
        <div className="summary-row total">
          <span>Total Price:</span>
          <strong>${totalPrice.toFixed(2)}</strong>
        </div>
        
        <button onClick={handleCheckout} className="checkout-btn">
          🚀 Proceed to Checkout
        </button>
        
        <p className="trace-hint">
          💡 Checkout creates a trace across <strong>all 4 services</strong>!
        </p>
      </div>
    </div>
  )
}

