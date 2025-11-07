/**
 * SuccessModal Component
 * ======================
 * 
 * Shows successful checkout confirmation with trace information.
 */

import './SuccessModal.css'

export default function SuccessModal({ result, onClose }) {
  if (!result) return null

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()}>
        <div className="success-icon">✅</div>
        
        <h2>Order Successful!</h2>
        
        <div className="success-details">
          <div className="detail-row">
            <span className="label">Order ID:</span>
            <code>{result.order_id}</code>
          </div>
          
          <div className="detail-row">
            <span className="label">Total:</span>
            <strong>${result.total?.toFixed(2) || '0.00'}</strong>
          </div>
          
          <div className="detail-row">
            <span className="label">Payment Status:</span>
            <span className="status success">{result.payment_status || 'approved'}</span>
          </div>
          
          {result.trace_id && (
            <div className="detail-row trace-info">
              <span className="label">Trace ID:</span>
              <code className="trace-id">{result.trace_id}</code>
            </div>
          )}
        </div>

        <div className="trace-explanation">
          <h3>🎯 Distributed Trace Created!</h3>
          <p>
            This checkout created a unified trace across <strong>all 4 services</strong>:
          </p>
          <ul>
            <li>✅ Frontend (Sentry SDK)</li>
            <li>✅ Gateway (Sentry + OpenTelemetry)</li>
            <li>✅ Products (Pure OTLP)</li>
            <li>✅ Payments (Native Sentry)</li>
          </ul>
          <p className="sentry-link">
            🔍 Check Sentry to see the complete trace with all spans!
          </p>
        </div>

        <button onClick={onClose} className="close-btn">
          Continue Shopping
        </button>
      </div>
    </div>
  )
}

