# Products Service

## Instrumentation Approach: Pure OpenTelemetry with OTLP Export

This service demonstrates the **vendor-neutral approach** - using ONLY OpenTelemetry packages and sending traces to Sentry via OTLP protocol.

## 🚫 No Sentry SDK!

**Critical:** This service has **ZERO** dependency on `sentry-sdk`. It uses:
- Pure OpenTelemetry packages only
- `OTLPSpanExporter` configured to send to Sentry's OTLP endpoint
- Standard W3C Trace Context propagation

## How It Works

### 1. OTLP Exporter Configuration

```python
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter

otlp_exporter = OTLPSpanExporter(
    endpoint="https://o{org_id}.ingest.sentry.io/api/{project_id}/envelope/",
    headers={"Authorization": f"Bearer {auth_token}"}
)
```

### 2. Standard OpenTelemetry Setup

```python
provider = TracerProvider(resource=resource)
provider.add_span_processor(BatchSpanProcessor(otlp_exporter))
trace.set_tracer_provider(provider)
```

### 3. W3C Trace Context Propagation

```python
from opentelemetry.trace.propagation.tracecontext import TraceContextTextMapPropagator
set_global_textmap(TraceContextTextMapPropagator())
```

This ensures trace context propagates correctly to/from other services (including those using Sentry SDK).

## Key Features

✅ **Vendor Neutrality** - Can switch to any OTLP-compatible backend  
✅ **Language Agnostic** - Same approach works in Go, Rust, Java, etc.  
✅ **Standard Protocol** - Uses OpenTelemetry standards (CNCF)  
✅ **Auto-instrumentation** - FastAPI and SQLite automatically traced  
✅ **Custom Spans** - Manual instrumentation for business logic  
✅ **Error Recording** - Exceptions recorded as span events  

## Key Files

- **`telemetry.py`** - 🌟 Pure OTel configuration with OTLP exporter (READ THIS!)
- **`app.py`** - FastAPI application with instrumented endpoints
- **`database.py`** - SQLite with sample product catalog
- **`requirements.txt`** - Notice: NO sentry-sdk!
- **`Dockerfile`** - Container configuration

## Benefits of This Approach

✅ **No vendor lock-in** - Easy to switch observability backends  
✅ **Leverage existing OTel investment** - No code changes needed  
✅ **Multi-backend strategy** - Send to multiple destinations  
✅ **Polyglot support** - Same approach across all languages  
✅ **Compliance-friendly** - Uses open standards  

## Trade-offs vs. Sentry SDK

### What You Get:
- ✅ Distributed tracing (full waterfall view)
- ✅ Span timing and attributes
- ✅ Custom spans and events
- ✅ Error spans with exceptions

### What You Don't Get (vs. Sentry SDK):
- ❌ Automatic breadcrumbs
- ❌ Rich error context (requires manual attributes)
- ❌ Automatic user context
- ❌ Session replay
- ❌ Suspect commits
- ❌ Performance score

## Endpoints

- `GET /health` - Health check
- `GET /api/products` - List all products
- `GET /api/products/{id}` - Get specific product
- `GET /api/products/search?q=<query>` - Search products
- `GET /api/products/category/{category}` - Filter by category
- `POST /api/products/{id}/reserve` - Reserve product inventory
- `GET /api/error/database` - Trigger database error (for demo)
- `GET /api/slow?delay=<seconds>` - Simulate slow query

## Running Locally

```bash
# Install dependencies
pip install -r requirements.txt

# Set environment variables
export SENTRY_OTLP_ENDPOINT="https://o{org}.ingest.sentry.io/api/{project}/envelope/"
export SENTRY_AUTH_TOKEN="your_auth_token_here"  # Optional, may be required
export SENTRY_ENVIRONMENT="development"
export SENTRY_RELEASE="1.0.0"

# Run the service
python app.py
```

## What to Look For in Sentry

When you make requests to this service, you'll see:

1. **Spans in Traces** - This service's spans appear in distributed traces
2. **Span Attributes** - Metadata you set via `span.set_attribute()`
3. **Span Events** - Exceptions and custom events
4. **Database Operations** - SQLite queries automatically traced
5. **Performance Data** - Timing for all operations

**But you WON'T see:**
- Rich Sentry error events (just span errors)
- Automatic breadcrumbs
- Enhanced user context

## OTLP Endpoint Configuration

Sentry's OTLP endpoint format may vary. Check Sentry documentation for:
- US region: `https://o{org}.ingest.us.sentry.io/api/{project}/envelope/`
- EU region: `https://o{org}.ingest.eu.sentry.io/api/{project}/envelope/`
- Or use the alternative format: `https://o{org}.ingest.sentry.io/api/{project}/otlp/v1/traces`

## Database

Uses SQLite with 8 sample products:
- Laptops, keyboards, monitors, accessories
- Automatic tracing of all SQL queries
- Demonstrates database performance monitoring

## Use Cases for This Approach

1. **Avoiding vendor lock-in**
2. **Existing OpenTelemetry instrumentation**
3. **Polyglot environments** (Go, Rust, etc.)
4. **Organizational policy** requiring open standards
5. **Multi-backend strategy** (send to multiple tools)
6. **Open source projects** (can't have vendor-specific code)



