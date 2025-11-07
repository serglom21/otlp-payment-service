# Architecture Overview

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         SENTRY PLATFORM                          │
│                                                                   │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │   Frontend   │  │  eCommerce   │  │  Products    │          │
│  │   Project    │  │   Backend    │  │   Service    │          │
│  │              │  │   Project    │  │   Project    │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
│         ▲                 ▲                  ▲                   │
│         │                 │                  │                   │
│    sentry-sdk       sentry-sdk       OTLP Endpoint              │
│   (Browser SDK)     (Python SDK)    (Vendor-Neutral)            │
└─────────────────────────────────────────────────────────────────┘
         │                 │                  │
         │                 │                  │
         ▼                 ▼                  ▼
┌─────────────────────────────────────────────────────────────────┐
│                      APPLICATION LAYER                           │
│                                                                   │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │   Frontend   │  │   Gateway    │  │   Products   │          │
│  │              │─▶│              │─▶│              │          │
│  │  React App   │  │ Flask + OTel │  │  FastAPI     │          │
│  │  Port: 5000  │  │ Port: 5001   │  │  Port: 5002  │          │
│  │              │  │              │  │              │          │
│  │  Sentry SDK  │  │ Sentry SDK   │  │   Pure OTel  │◀┐       │
│  │  + Browser   │  │  + OTel      │  │   (No Sentry)│ │       │
│  │  Tracing     │  │  Hybrid Mode │  │   OTLP Only  │ │       │
│  └──────────────┘  └──────┬───────┘  └──────────────┘ │       │
│                            │                            │       │
│                            │                            │       │
│                            ▼                            │       │
│                     ┌──────────────┐                   │       │
│                     │   Payments   │                   │       │
│                     │              │                   │       │
│                     │  Flask App   │                   │       │
│                     │  Port: 5003  │                   │       │
│                     │              │                   │       │
│                     │ Native Sentry│                   │       │
│                     │  (Pure SDK)  │                   │       │
│                     └──────────────┘                   │       │
│                                                         │       │
└─────────────────────────────────────────────────────────┼───────┘
                                                          │
                        SQLite Database                   │
                        (Products)                        │
                        Instrumented with OTel ───────────┘
```

## Service Comparison

| Service | Framework | Instrumentation | Sentry SDK | OTel SDK | Export Method | Purpose |
|---------|-----------|----------------|------------|----------|---------------|---------|
| **Frontend** | React + Vite | Sentry Browser SDK | ✅ Yes | ❌ No | Direct to Sentry | Demonstrates `propagateTraceparent` |
| **Gateway** | Flask | Hybrid (Sentry + OTel) | ✅ Yes | ✅ Yes | SentrySpanProcessor | Demonstrates hybrid approach |
| **Products** | FastAPI | Pure OpenTelemetry | ❌ No | ✅ Yes | OTLP HTTP Exporter | Demonstrates vendor-neutral OTLP |
| **Payments** | Flask | Native Sentry | ✅ Yes | ❌ No | Direct to Sentry | Traditional Sentry approach |

## Trace Propagation Headers

### Traditional Sentry Approach (Without propagateTraceparent)

```
Frontend Request
  ├─ sentry-trace: 1234567890abcdef-1234567890abcdef-1
  └─ baggage: sentry-environment=development,...

Gateway (Can Continue)
  └─ ✅ Receives sentry-trace, continues trace

Products (Cannot Continue)
  └─ ❌ No Sentry SDK, cannot read sentry-trace
  └─ ❌ Trace breaks here!

Payments (Can Continue)
  └─ ✅ Receives sentry-trace, continues trace

Result: Split traces, no unified view
```

### With propagateTraceparent: true (W3C Trace Context)

```
Frontend Request
  ├─ sentry-trace: 1234567890abcdef-1234567890abcdef-1
  ├─ baggage: sentry-environment=development,...
  └─ traceparent: 00-abc123def456-789ghi012jkl-01  ← W3C Standard!

Gateway (Hybrid - Reads Both)
  ├─ ✅ Receives sentry-trace (Sentry SDK)
  ├─ ✅ Receives traceparent (OTel SDK)
  └─ ✅ Continues trace using SentryPropagator

Products (Pure OTel - Reads W3C)
  ├─ ✅ Receives traceparent (W3C standard)
  ├─ ✅ Extracts trace context using OTel
  └─ ✅ Continues trace! No Sentry SDK needed!

Payments (Native Sentry)
  ├─ ✅ Receives sentry-trace (Sentry SDK)
  └─ ✅ Continues trace

Result: Single unified trace across all services! ✨
```

## Data Flow: Checkout Example

### Step-by-Step Trace Flow

```
1. User clicks "Complete Checkout" in Browser
   │
   ├─ Frontend creates Sentry transaction
   │  └─ Transaction name: "Checkout Flow"
   │  └─ Operation: "checkout"
   │
   ▼
2. fetch('/api/checkout', {...})
   │
   ├─ Sentry SDK intercepts request
   ├─ Adds headers:
   │  ├─ sentry-trace: [trace-id]-[span-id]-[sampled]
   │  ├─ baggage: [dynamic sampling context]
   │  └─ traceparent: 00-[trace-id]-[parent-span-id]-01  ← KEY!
   │
   ▼
3. Gateway Service (Sentry + OTel Hybrid)
   │
   ├─ Receives request with 3 headers
   ├─ SentryPropagator extracts trace context
   ├─ Creates Flask span: "POST /api/checkout"
   ├─ Validates checkout data
   │  └─ Custom span: "checkout.validation"
   │
   ├─ Makes request to Products Service
   │  └─ OTel instrumentation adds traceparent header
   │
   ▼
4. Products Service (Pure OpenTelemetry + OTLP)
   │
   ├─ Receives traceparent header (W3C standard)
   ├─ OTel context extractor parses header
   ├─ Creates FastAPI span: "GET /products/{id}"
   ├─ Checks inventory in SQLite
   │  ├─ SQLite3Instrumentor creates span
   │  └─ Span: "SELECT * FROM products WHERE id=?"
   │
   ├─ Exports spans via OTLPSpanExporter
   │  └─ OTLP HTTP endpoint: Sentry OTLP ingestion
   │  └─ Header: x-sentry-auth with public key
   │
   ├─ Returns to Gateway with traceparent
   │
   ▼
5. Gateway calls Payments Service
   │
   ├─ Requests instrumentation adds sentry-trace header
   │
   ▼
6. Payments Service (Native Sentry SDK)
   │
   ├─ Receives sentry-trace header
   ├─ Sentry SDK continues trace
   ├─ Creates Flask span: "POST /process"
   ├─ Processes payment
   │  └─ Custom span: "payment.charge"
   │
   ├─ Returns payment result
   │
   ▼
7. Response flows back to Frontend
   │
   ├─ Gateway aggregates results
   ├─ Returns order confirmation
   │
   ▼
8. Frontend receives response
   │
   ├─ Sentry transaction finishes
   ├─ Shows success modal
   └─ Displays trace ID to user

RESULT: Single unified trace visible in Sentry! ✨
```

## Instrumentation Details

### Frontend (React)

**File:** `frontend/src/main.jsx`

```javascript
Sentry.init({
  dsn: FRONTEND_DSN,
  integrations: [
    Sentry.browserTracingIntegration(),
    Sentry.replayIntegration(),
  ],
  tracesSampleRate: 1.0,
  
  // KEY CONFIGURATION
  propagateTraceparent: true,  // ← Enables W3C Trace Context!
  tracePropagationTargets: [
    'localhost',
    /^http:\/\/localhost:500[1-3]/,
  ],
})
```

**What happens:**
- Sentry SDK automatically instruments fetch/XHR
- Adds `sentry-trace` header (always)
- Adds `baggage` header (dynamic sampling)
- **Adds `traceparent` header** (because `propagateTraceparent: true`)

---

### Gateway (Flask + Hybrid)

**File:** `services/gateway/telemetry.py`

```python
sentry_sdk.init(
    dsn=SENTRY_DSN,
    instrumenter="otel",  # ← Use OpenTelemetry!
    integrations=[
        FlaskIntegration(),
        RequestsIntegration(),
    ],
)

# Configure OpenTelemetry
provider = TracerProvider(resource=resource)
provider.add_span_processor(SentrySpanProcessor())  # ← Bridge OTel → Sentry
trace.set_tracer_provider(provider)

# Use Sentry's propagator for W3C support
set_global_textmap(SentryPropagator())  # ← Reads/writes traceparent!

# Auto-instrumentation
FlaskInstrumentor().instrument()
RequestsInstrumentor().instrument()
```

**What happens:**
- Sentry SDK creates spans
- OTel integration wraps them as OTel spans
- `SentrySpanProcessor` sends spans to Sentry
- `SentryPropagator` handles W3C `traceparent` headers
- Requests to downstream services include `traceparent`

---

### Products (FastAPI + Pure OTel)

**File:** `services/products/telemetry.py`

```python
# NO SENTRY SDK!
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter

# Configure resource
resource = Resource.create({
    SERVICE_NAME: "products-service",
    # ...
})

# Create TracerProvider
provider = TracerProvider(resource=resource)

# Export to Sentry via OTLP
otlp_exporter = OTLPSpanExporter(
    endpoint=SENTRY_OTLP_ENDPOINT,  # Sentry OTLP ingestion URL
    headers={
        "x-sentry-auth": f"sentry sentry_key={PUBLIC_KEY}"
    },
)
provider.add_span_processor(BatchSpanProcessor(otlp_exporter))

trace.set_tracer_provider(provider)

# Auto-instrumentation
FastAPIInstrumentor().instrument_app(app)
SQLite3Instrumentor().instrument()
```

**What happens:**
- Pure OpenTelemetry instrumentation
- No Sentry-specific code
- Reads `traceparent` header (W3C standard)
- Creates OTel spans
- Exports to Sentry via OTLP HTTP endpoint
- Sentry ingests and displays as native spans

---

### Payments (Flask + Native Sentry)

**File:** `services/payments/app.py`

```python
sentry_sdk.init(
    dsn=SENTRY_DSN,
    integrations=[FlaskIntegration()],
    traces_sample_rate=1.0,
)

# Traditional Sentry usage
@app.route('/process', methods=['POST'])
def process_payment():
    with sentry_sdk.start_span(op="payment", description="Process payment"):
        # Payment logic
        pass
```

**What happens:**
- Traditional Sentry SDK usage
- Reads `sentry-trace` header
- Creates native Sentry spans
- Directly sends to Sentry

---

## Key Insights

### 1. Mixed Instrumentation is Possible

You can have:
- Pure Sentry SDK services (Payments)
- Hybrid Sentry + OTel services (Gateway)
- Pure OTel services (Products)

All participating in the **same distributed trace**!

### 2. W3C Trace Context is the Bridge

The `traceparent` header is the standard that enables this:
- Format: `00-[trace-id]-[parent-span-id]-[flags]`
- Vendor-neutral (not Sentry-specific)
- Supported by all OpenTelemetry implementations
- Allows pure OTel services to participate

### 3. OTLP is Vendor-Neutral

The Products service:
- Has zero Sentry-specific code
- Could send to any OTLP-compatible backend
- Switching from Sentry to another vendor = change endpoint URL
- No code changes needed!

### 4. Sentry's OTLP Support is Powerful

Sentry can:
- Ingest OTLP data from any OTel SDK
- Correlate OTLP spans with Sentry SDK spans
- Display unified traces across mixed instrumentation
- Apply Sentry features (releases, environments, users) to OTLP data

### 5. propagateTraceparent Unlocks Full Tracing

Without `propagateTraceparent: true`:
- Frontend → Gateway ✅ (sentry-trace)
- Gateway → Products ❌ (no compatible header)
- Products → isolated trace
- Gateway → Payments ✅ (sentry-trace)

With `propagateTraceparent: true`:
- Frontend → Gateway ✅ (traceparent + sentry-trace)
- Gateway → Products ✅ (traceparent)
- Products → Payments ✅ (traceparent via Gateway)
- **Single unified trace!**

---

## Benefits of This Architecture

### For Frontend Teams
- Standards-based tracing
- Works with any backend (Sentry or not)
- Better visibility into backend performance
- Easier debugging of full-stack issues

### For Backend Teams
- Freedom to use OpenTelemetry
- No vendor lock-in
- Can migrate services incrementally
- Mix Sentry SDK and pure OTel as needed

### For Platform Teams
- Unified observability across all services
- Single trace view in Sentry
- Support for polyglot architectures
- Future-proof (W3C standard)

### For the Business
- Faster debugging (see full request flow)
- Better performance insights
- Reduced MTTR (mean time to resolution)
- Flexibility in tooling choices

---

## Further Reading

- [W3C Trace Context Specification](https://www.w3.org/TR/trace-context/)
- [Sentry OTLP Support Documentation](https://docs.sentry.io/concepts/otlp/)
- [Sentry propagateTraceparent Option](https://docs.sentry.io/platforms/javascript/configuration/options/#propagateTraceparent)
- [OpenTelemetry Specification](https://opentelemetry.io/docs/specs/otel/)
- [OpenTelemetry Python](https://opentelemetry.io/docs/instrumentation/python/)
- [Sentry + OpenTelemetry](https://docs.sentry.io/platforms/python/tracing/instrumentation/opentelemetry/)

