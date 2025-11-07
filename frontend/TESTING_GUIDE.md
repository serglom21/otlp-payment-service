# Frontend Testing Guide

## Setup Instructions

### 1. Install Dependencies

```bash
cd frontend
npm install
```

### 2. Configure Sentry

Create a `.env` file from the template:

```bash
cp .env.example .env
```

Edit `.env` and add your **frontend-specific** Sentry DSN:

```bash
VITE_SENTRY_DSN=https://YOUR_PUBLIC_KEY@oYOUR_ORG_ID.ingest.sentry.io/YOUR_PROJECT_ID
VITE_SENTRY_ENVIRONMENT=development
VITE_SENTRY_RELEASE=otlp-demo-frontend@1.0.0
VITE_GATEWAY_URL=http://localhost:5001
```

**Important:** This should be a **separate Sentry project** for the frontend, not the same as your backend projects.

### 3. Start Backend Services

Make sure all backend services are running:

```bash
cd ..
make up
```

Verify they're healthy:

```bash
make status
```

### 4. Start Frontend Dev Server

```bash
cd frontend
npm run dev
```

Visit: http://localhost:5000

## Testing Scenarios

### Scenario 1: View Products (Basic Trace)

**Goal:** Test trace propagation from frontend to backend services.

1. Open the app at http://localhost:5000
2. Products should load automatically
3. Open Browser DevTools → Network tab
4. Find the request to `/api/products`
5. Inspect the **Request Headers** - you should see:
   - `sentry-trace`
   - `baggage`
   - **`traceparent`** ← This is the key W3C header!

**Expected Sentry Behavior:**
- Trace starts in **frontend project**
- Continues in **ecommerce-backend project** (Gateway)
- Continues in **products-service project** (Products)

**To View in Sentry:**
1. Go to your **frontend Sentry project**
2. Navigate to Performance → Traces
3. Find the "Load Products" transaction
4. Click to see the trace - you should see spans from all services!

---

### Scenario 2: Complete Checkout (Full Distributed Trace)

**Goal:** Create a trace across ALL 4 services (Frontend → Gateway → Products → Payments).

1. Add products to cart (click "Add to Cart" on 2-3 products)
2. Review cart (shows items, quantities, total)
3. Click "Proceed to Checkout"
4. Fill out the checkout form:
   - Email: `test@example.com`
   - Payment Method: Credit Card (default)
5. Click "Complete Checkout"
6. Success modal should appear with:
   - Order ID
   - Payment status
   - **Trace ID** ← Note this!

**Expected Sentry Behavior:**
- Single unified trace across all 4 services
- Frontend → Gateway → Products (inventory check) → Payments (process payment)

**To View in Sentry:**
1. Copy the Trace ID from the success modal
2. Go to Sentry → Performance → Trace Explorer
3. Search for the trace ID
4. You should see:
   - Frontend transaction (Browser)
   - Gateway spans (HTTP, validation)
   - Products spans (database queries)
   - Payments spans (payment processing)

**Key Insight:**
The `traceparent` header (W3C standard) allows the **pure OTLP Products service** to participate in the trace without any Sentry-specific code!

---

### Scenario 3: Observe Headers in DevTools

**Goal:** See the actual headers being sent for trace propagation.

1. Open Browser DevTools (F12)
2. Go to Network tab
3. Add a product to cart
4. Click "Proceed to Checkout"
5. Fill form and submit
6. Find the `/api/checkout` request in Network tab
7. Inspect **Request Headers**

**You should see these 3 headers:**

```
sentry-trace: 1234567890abcdef-1234567890abcdef-1
baggage: sentry-environment=development,sentry-release=otlp-demo-frontend@1.0.0,...
traceparent: 00-1234567890abcdef1234567890abcdef-1234567890abcdef-01
```

**What they do:**
- `sentry-trace`: Sentry's proprietary format for trace continuation
- `baggage`: Dynamic sampling context (Sentry-specific)
- **`traceparent`**: W3C Trace Context standard (vendor-neutral!)

The `traceparent` header is what enables the **Products service** (pure OTLP) to participate in the trace!

---

## Debugging Tips

### Products Not Loading?

**Check:**
1. Backend services running: `make status`
2. Gateway is healthy: `curl http://localhost:5001/health`
3. Products is healthy: `curl http://localhost:5002/health`
4. Browser console for errors

### Checkout Failing?

**Check:**
1. All 3 backend services (Gateway, Products, Payments) are running
2. Products have stock available
3. Browser console for API errors
4. Gateway logs: `docker logs otlp-demo-gateway`

### Traces Not Appearing in Sentry?

**Check:**
1. Correct Sentry DSN in `.env`
2. DSN is for a **frontend project** (JavaScript/React)
3. Sample rate is 1.0 (100%)
4. Check browser console for Sentry initialization errors
5. Verify `propagateTraceparent: true` in `src/main.jsx`

### Traces Are Split Across Multiple Projects?

This is **expected behavior** in this demo:
- **Frontend traces** → Frontend project
- **Gateway & Payments traces** → ecommerce-backend project
- **Products traces** → products-service project

This demonstrates how OTLP allows different services to send to different Sentry projects while maintaining trace continuity.

---

## Browser Console Logs

When running the demo, you should see helpful console logs:

```
[API] GET http://localhost:5001/api/products
✅ Added to cart: Wireless Headphones
[API] POST http://localhost:5001/api/checkout
🚀 Starting checkout - this will create a trace across all services!
✅ Checkout successful: {order_id: "...", trace_id: "..."}
🎉 Checkout completed! Check Sentry for the distributed trace.
```

---

## Performance Monitoring

The Sentry SDK automatically tracks:

- **Page Load Performance**: Initial page load time
- **Navigation Performance**: Route changes (if using router)
- **API Call Duration**: Time for each fetch request
- **Component Render Time**: React component performance

All of this is visible in Sentry Performance → Transactions!

---

## Session Replay

With `replaysSessionSampleRate: 0.1` and `replaysOnErrorSampleRate: 1.0`:

- 10% of sessions are recorded
- 100% of sessions with errors are recorded

To view replays:
1. Go to Sentry → Replays
2. Find a session
3. Watch the user interaction replay

This is incredibly useful for debugging frontend issues!

---

## Common Issues

### CORS Errors

If you see CORS errors, the Vite proxy should handle this. Make sure:
1. Vite dev server is running on port 5000
2. Gateway is on port 5001
3. Proxy config in `vite.config.js` is correct

### Environment Variables Not Loading

Vite requires `VITE_` prefix for env vars:
- ✅ `VITE_SENTRY_DSN`
- ❌ `SENTRY_DSN`

After changing `.env`, restart the dev server.

---

## Next Steps

After verifying the frontend works:

1. **Explore Sentry Performance**
   - View traces across all services
   - Analyze span durations
   - Identify bottlenecks

2. **Test Error Scenarios**
   - Try checking out with 0 items (should fail)
   - Try when backend is down (error handling)
   - View errors in Sentry Issues

3. **Observe the Difference**
   - Compare traces with/without `propagateTraceparent`
   - See how W3C headers enable vendor-neutral tracing
   - Understand the power of OTLP

4. **Customize & Extend**
   - Add more products
   - Add search functionality
   - Add custom Sentry spans
   - Experiment with sampling rates

---

## Resources

- [Sentry propagateTraceparent docs](https://docs.sentry.io/platforms/javascript/configuration/options/#propagatetraceparent)
- [W3C Trace Context](https://www.w3.org/TR/trace-context/)
- [Sentry OTLP Support](https://docs.sentry.io/concepts/otlp/)
- [OpenTelemetry JavaScript](https://opentelemetry.io/docs/instrumentation/js/)

