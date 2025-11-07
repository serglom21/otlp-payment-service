# API Gateway Service

## Instrumentation Approach: Sentry SDK + OpenTelemetry (Hybrid)

This service demonstrates the **hybrid approach** - using Sentry SDK with OpenTelemetry instrumentation.

### How It Works

1. **Sentry SDK** is initialized with `instrumenter="otel"`
2. **OpenTelemetry TracerProvider** is configured with `SentrySpanProcessor`
3. **SentryPropagator** ensures trace context propagates to downstream services
4. **Auto-instrumentation** captures Flask requests and outgoing HTTP calls

### Key Files

- **`telemetry.py`** - Telemetry configuration (READ THIS FIRST!)
- **`app.py`** - Flask application with instrumented endpoints
- **`requirements.txt`** - Dependencies with explanations
- **`Dockerfile`** - Container configuration

### Benefits of This Approach

✅ Full Sentry features (errors, breadcrumbs, releases, user context)  
✅ OpenTelemetry compatibility (works with pure OTel services)  
✅ Automatic instrumentation for common frameworks  
✅ Best of both worlds!

### Endpoints

- `GET /health` - Health check
- `GET /api/products` - List all products (proxies to Products service)
- `GET /api/products/<id>` - Get specific product
- `GET /api/products/search?q=<query>` - Search products
- `POST /api/checkout` - Complete checkout (multi-service distributed trace)
- `GET /api/error` - Trigger intentional error (for demo)
- `GET /api/slow?delay=<seconds>` - Simulate slow operation

### Running Locally

```bash
# Install dependencies
pip install -r requirements.txt

# Set environment variables (copy from .env.example)
export SENTRY_DSN="your_dsn_here"
export PRODUCTS_URL="http://localhost:5002"
export PAYMENTS_URL="http://localhost:5003"

# Run the service
python app.py
```

### What to Look For in Sentry

When you make requests to this service, you'll see in Sentry:

1. **Transactions** - One for each HTTP request
2. **Spans** - Nested operations within transactions
3. **Distributed Traces** - Traces spanning multiple services
4. **Error Context** - Exceptions linked to their traces
5. **Custom Attributes** - Metadata added via `span.set_attribute()`





