# Setup Guide - Sentry OTLP Demo

Complete step-by-step guide to set up and run the demo.

## 📋 Prerequisites

- Docker and Docker Compose installed
- A Sentry account (free tier works fine)
- Python 3.9+ (for local development, optional)
- `curl` or similar HTTP client for testing

## 🔧 Step 1: Create Sentry Project

### 1.1 Sign up for Sentry

If you don't have a Sentry account:
1. Go to [sentry.io](https://sentry.io)
2. Sign up for a free account
3. Create an organization

### 1.2 Create a Project

1. In Sentry dashboard, click **"Create Project"**
2. Select **Python** as the platform
3. Set **Alert frequency** to your preference
4. Name it: `otlp-demo` (or any name you prefer)
5. Click **"Create Project"**

### 1.3 Get Your DSN

After creating the project:
1. You'll see a page with your DSN
2. It looks like: `https://abc123@o456.ingest.sentry.io/789`
3. **Save this DSN** - you'll need it in Step 2

Or find it later:
- Go to **Settings** → **Projects** → **[Your Project]**
- Click on **Client Keys (DSN)**
- Copy the DSN

## 🔑 Step 2: Configure Environment Variables

### 2.1 Copy Environment Template

```bash
cd /path/to/otlp-demo
cp .env.example .env
```

### 2.2 Edit `.env` File

Open `.env` in your text editor and configure:

```bash
# Required: Your Sentry DSN
SENTRY_DSN=https://your-actual-dsn@o123.ingest.sentry.io/456

# Required: Sentry OTLP Endpoint for Products service
# Format: https://o{org_id}.ingest.sentry.io/api/{project_id}/envelope/
# Extract org_id and project_id from your DSN
SENTRY_OTLP_ENDPOINT=https://o123.ingest.sentry.io/api/456/envelope/

# Optional: Auth token (may be required depending on Sentry setup)
# Create at: Settings → Auth Tokens
# Leave empty if not required
SENTRY_AUTH_TOKEN=

# Environment and release tracking
SENTRY_ENVIRONMENT=development
SENTRY_RELEASE=otlp-demo@1.0.0

# Tracing configuration (1.0 = 100% of traces captured)
TRACES_SAMPLE_RATE=1.0

# Debug mode
DEBUG=true
```

### 2.3 How to Get OTLP Endpoint

Your OTLP endpoint is derived from your DSN:

**DSN format:**
```
https://PUBLIC_KEY@o{ORG_ID}.ingest.sentry.io/{PROJECT_ID}
```

**OTLP endpoint format:**
```
https://o{ORG_ID}.ingest.sentry.io/api/{PROJECT_ID}/envelope/
```

**Example:**
- DSN: `https://abc123@o456789.ingest.sentry.io/987654`
- OTLP Endpoint: `https://o456789.ingest.sentry.io/api/987654/envelope/`

### 2.4 Authentication Token (Optional)

Some Sentry configurations may require an auth token for OTLP:

1. Go to Sentry dashboard
2. **Settings** → **Auth Tokens**
3. Click **"Create New Token"**
4. Scopes needed: `project:read`, `project:write`
5. Copy the token to `SENTRY_AUTH_TOKEN` in `.env`

**Note:** Try without a token first. If the Products service can't send traces, then add the token.

## 🚀 Step 3: Start the Services

### 3.1 Build Docker Images

```bash
docker-compose build
```

This will:
- Build Gateway service (Sentry SDK + OTel)
- Build Products service (Pure OTel)
- Build Payments service (Native Sentry)

### 3.2 Start All Services

```bash
docker-compose up -d
```

Or use the Makefile:
```bash
make up
```

### 3.3 Verify Services Are Running

```bash
# Check status
docker-compose ps

# Or
make status
```

You should see all 3 services running:
- `otlp-demo-gateway` on port 5001
- `otlp-demo-products` on port 5002
- `otlp-demo-payments` on port 5003

### 3.4 Check Health

```bash
curl http://localhost:5001/health
curl http://localhost:5002/health
curl http://localhost:5003/health
```

Or use the Makefile:
```bash
make test-health
```

## 🧪 Step 4: Test the Demo

### 4.1 Simple Product Listing

```bash
curl http://localhost:5001/api/products
```

This creates a distributed trace: Gateway → Products

### 4.2 Complete Checkout (Full Distributed Trace!)

```bash
curl -X POST http://localhost:5001/api/checkout \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user123",
    "items": [
      {"product_id": "prod_1", "quantity": 2}
    ],
    "payment_method": "credit_card"
  }'
```

This creates a complete trace across all 3 services:
- Gateway (Sentry SDK + OTel)
- Products (Pure OTel via OTLP)
- Payments (Native Sentry)

### 4.3 Trigger an Error

```bash
curl http://localhost:5001/api/error
```

This demonstrates error tracking with full trace context.

### 4.4 Test Performance Monitoring

```bash
curl "http://localhost:5001/api/slow?delay=3"
```

This shows performance monitoring with slow operations.

### 4.5 Run Full Demo Scenario

```bash
make demo
```

This runs a complete demo scenario with multiple requests.

## 📊 Step 5: View Results in Sentry

### 5.1 Go to Sentry Dashboard

1. Open [sentry.io](https://sentry.io)
2. Select your organization
3. Select the `otlp-demo` project

### 5.2 View Distributed Traces

1. Click on **"Performance"** in the left sidebar
2. You'll see a list of transactions
3. Look for:
   - `POST /api/checkout` - Full distributed trace
   - `GET /api/products` - Gateway → Products trace
   - Various other endpoints

4. Click on any transaction to see:
   - **Waterfall view** showing all spans
   - **Service breakdown** (Gateway, Products, Payments)
   - **Span details** with custom attributes

### 5.3 View Errors

1. Click on **"Issues"** in the left sidebar
2. You should see errors from:
   - Gateway service
   - Products service
   - Payments service

3. Click on an error to see:
   - Stack trace
   - Breadcrumbs (for services with Sentry SDK)
   - Associated trace (click to see full distributed trace!)
   - User context
   - Request details

### 5.4 Compare Instrumentation Approaches

Look at traces from different services:

**Gateway (Hybrid - Sentry + OTel):**
- Rich span details
- Automatic breadcrumbs
- Full error context

**Products (Pure OTel via OTLP):**
- Basic span details
- Manual attributes only
- Errors as span events

**Payments (Native Sentry):**
- Full Sentry features
- Automatic breadcrumbs
- Rich error tracking
- User context

All three appear in the **same unified trace**! 🎉

## 🔍 Step 6: Explore Different Scenarios

### Scenario 1: Happy Path

```bash
make test-checkout
```

Check Sentry for a clean, successful trace across all services.

### Scenario 2: Error Scenario

```bash
make test-error
```

Check Sentry Issues to see error capture with trace context.

### Scenario 3: Performance Issues

```bash
curl "http://localhost:5001/api/slow?delay=5"
```

Check Sentry Performance to see slow operation highlighted.

### Scenario 4: Invalid Product

```bash
curl http://localhost:5001/api/products/invalid_id
```

See how 404 errors are tracked.

### Scenario 5: High-Value Payment

```bash
curl -X POST http://localhost:5003/api/payments/process \
  -H "Content-Type: application/json" \
  -d '{"amount":5000,"method":"credit_card","user_id":"user_vip"}'
```

Triggers fraud detection warning - check for the message in Sentry.

## 📝 Step 7: View Logs (Optional)

### View All Logs

```bash
docker-compose logs -f
```

Or:
```bash
make logs
```

### View Service-Specific Logs

```bash
# Gateway
make logs-gateway

# Products
make logs-products

# Payments
make logs-payments
```

## 🛠️ Troubleshooting

### Problem: Services won't start

**Solution:**
```bash
# Check logs
docker-compose logs

# Rebuild
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

### Problem: No traces in Sentry

**Check 1: Environment variables**
```bash
# Verify .env file exists and has correct values
cat .env | grep SENTRY
```

**Check 2: Service logs**
```bash
# Look for Sentry initialization messages
docker-compose logs gateway | grep -i sentry
docker-compose logs products | grep -i otel
```

**Check 3: Products service OTLP config**
```bash
# Check if OTLP endpoint is correct
docker-compose logs products | grep -i otlp
```

If you see authentication errors, you may need to set `SENTRY_AUTH_TOKEN`.

### Problem: Products service not sending traces

The Products service uses pure OTel with OTLP. Common issues:

1. **Wrong OTLP endpoint format**
   - Make sure it matches: `https://o{org}.ingest.sentry.io/api/{project}/envelope/`

2. **Missing auth token**
   - Some Sentry setups require `SENTRY_AUTH_TOKEN`
   - Create one in Sentry Settings → Auth Tokens

3. **Wrong region**
   - US: `https://o{org}.ingest.us.sentry.io/...`
   - EU: `https://o{org}.ingest.eu.sentry.io/...`

### Problem: Port conflicts

If ports 5001-5003 are in use:

Edit `docker-compose.yml` to change ports:
```yaml
ports:
  - "5001:5001"  # Change 5001 to another port
```

## 🧹 Cleanup

### Stop services (keep data)

```bash
docker-compose down
```

Or:
```bash
make down
```

### Stop and remove all data

```bash
docker-compose down -v
```

Or:
```bash
make clean
```

## 🎯 Next Steps

1. **Explore the code:**
   - Read `services/gateway/telemetry.py` - Hybrid approach
   - Read `services/products/telemetry.py` - Pure OTel with OTLP
   - Read `services/payments/telemetry.py` - Native Sentry

2. **Experiment:**
   - Modify span attributes
   - Add custom spans
   - Try different error scenarios

3. **Customize:**
   - Add more endpoints
   - Integrate real databases
   - Add more services

## 📚 Resources

- [Sentry OpenTelemetry Docs](https://docs.sentry.io/platforms/python/tracing/instrumentation/opentelemetry/)
- [OpenTelemetry Python](https://opentelemetry.io/docs/languages/python/)
- [Sentry Performance Monitoring](https://docs.sentry.io/product/performance/)
- [Distributed Tracing](https://docs.sentry.io/product/sentry-basics/tracing/distributed-tracing/)




