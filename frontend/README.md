# Frontend - Sentry OTLP Demo

## Purpose

This frontend demonstrates **W3C traceparent propagation** from Sentry Browser SDK to OpenTelemetry backend services.

## Key Feature: propagateTraceparent

```javascript
Sentry.init({
  propagateTraceparent: true,  // ← Adds W3C traceparent header!
  tracePropagationTargets: ['localhost', /^http:\/\/localhost:500[1-3]/],
})
```

This enables distributed tracing:
```
Frontend (Sentry) → Gateway (Sentry+OTel) → Products (Pure OTLP) → Payments (Sentry)
```

## Tech Stack

- **React 18** - UI framework
- **Vite** - Build tool (fast, modern)
- **Sentry Browser SDK** - Error tracking & performance monitoring
- **Port**: 5000

## Current Status: Phase 1 Complete ✅

### What's Included:

- ✅ Project structure
- ✅ package.json with dependencies
- ✅ Sentry initialization with `propagateTraceparent: true`
- ✅ Vite configuration
- ✅ Basic HTML & CSS
- ✅ Skeleton components (App.jsx, API client)

### NOT Yet Implemented (Phase 2+):

- ❌ Actual UI components (ProductList, Cart, Checkout)
- ❌ API client implementation
- ❌ State management
- ❌ Dockerfile

## Setup Instructions

### 1. Install Dependencies

```bash
cd frontend
npm install
```

### 2. Configure Environment

```bash
cp .env.example .env
# Edit .env with your Sentry DSN for frontend project
```

### 3. Run Development Server

```bash
npm run dev
```

Frontend will be available at: http://localhost:5000

## Configuration

### Environment Variables

- `VITE_SENTRY_DSN` - Sentry DSN for frontend project
- `VITE_SENTRY_ENVIRONMENT` - Environment (development/production)
- `VITE_SENTRY_RELEASE` - Release version
- `VITE_GATEWAY_URL` - Backend Gateway URL (default: http://localhost:5001)

### Sentry Features Enabled

- ✅ Browser Tracing
- ✅ Session Replay
- ✅ **W3C traceparent propagation** (key feature!)
- ✅ Performance monitoring
- ✅ Error tracking

## Trace Propagation Flow

When the frontend makes an API call:

1. **Sentry SDK** creates a transaction
2. **Automatic instrumentation** wraps fetch call
3. **Headers added automatically**:
   - `sentry-trace` (Sentry's format)
   - `baggage` (Dynamic sampling context)
   - `traceparent` (W3C standard - because `propagateTraceparent: true`)

4. **Gateway receives** all three headers
5. **Trace continues** through Products and Payments services
6. **Single unified trace** visible in Sentry!

## Next Steps (Phase 2)

After review and approval:
- Implement ProductList component
- Implement Cart component
- Implement Checkout component
- Complete API client functions
- Add loading states and error handling

## Documentation

- [Sentry propagateTraceparent docs](https://docs.sentry.io/platforms/javascript/configuration/options/#propagateTraceparent)
- [W3C Trace Context](https://www.w3.org/TR/trace-context/)



