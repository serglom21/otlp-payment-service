/**
 * Frontend Entry Point - Sentry OTLP Demo
 * =========================================
 * 
 * This demonstrates:
 * - Sentry Browser SDK initialization
 * - propagateTraceparent: true (KEY FEATURE!)
 * - W3C traceparent header propagation to backend
 * 
 * Trace Flow:
 * Frontend (Sentry) → Gateway (Sentry+OTel) → Products (Pure OTel) → Payments (Sentry)
 */

import React from 'react'
import ReactDOM from 'react-dom/client'
import * as Sentry from '@sentry/react'
import App from './App.jsx'
import './index.css'

// ============================================================================
// SENTRY INITIALIZATION
// ============================================================================

Sentry.init({
  // DSN for frontend project (from environment variable)
  dsn: import.meta.env.VITE_SENTRY_DSN,
  
  // Environment and release tracking
  environment: import.meta.env.VITE_SENTRY_ENVIRONMENT || 'development',
  release: import.meta.env.VITE_SENTRY_RELEASE || 'otlp-demo-frontend@1.0.0',
  
  // Browser tracing integration
  integrations: [
    Sentry.browserTracingIntegration({
      // Automatically instrument navigation
      tracingOrigins: ['localhost', /^\//],
    }),
    Sentry.replayIntegration({
      // Session replay for debugging
      maskAllText: false,
      blockAllMedia: false,
    }),
  ],
  
  // Performance Monitoring
  tracesSampleRate: 1.0, // Capture 100% of transactions for demo
  
  // ========================================================================
  // KEY FEATURE: propagateTraceparent
  // ========================================================================
  // This adds W3C traceparent header to outgoing requests
  // Enables trace propagation to OpenTelemetry backend services!
  propagateTraceparent: true,
  
  // Control which requests get traceparent header
  tracePropagationTargets: [
    'localhost',
    /^http:\/\/localhost:500[0-3]/, // Frontend, Gateway, Products, Payments
    /^http:\/\/localhost:5001\/api/, // Gateway API
  ],
  
  // Session Replay
  replaysSessionSampleRate: 0.1,
  replaysOnErrorSampleRate: 1.0,
  
  // Debug mode for development
  debug: import.meta.env.DEV,
  
  // Send default PII (for demo purposes)
  sendDefaultPii: true,
})

// ============================================================================
// RENDER APP
// ============================================================================

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
)



