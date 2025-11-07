# Sentry OTLP Demo - Mixed Instrumentation Architecture

A comprehensive demonstration of Sentry's OpenTelemetry Protocol (OTLP) support, showcasing three different instrumentation approaches in a distributed microservices architecture.

## 🎯 Purpose

This demo showcases:
- **Sentry's OTLP ingestion** - accepting traces from pure OpenTelemetry services
- **Mixed instrumentation** - different SDKs working together in distributed tracing
- **End-to-end tracing** - unified trace view across heterogeneous services
- **Real-world scenarios** - practical implementation patterns

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         User Request                             │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
        ┌────────────────────────────────────────┐
        │   API Gateway (Port 5001)              │
        │   Instrumentation: Sentry SDK + OTel   │
        │   - sentry-sdk[opentelemetry]          │
        │   - instrumenter="otel"                │
        │   - SentrySpanProcessor                │
        └──────────────┬─────────────────────────┘
                       │
            ┌──────────┴──────────┐
            │                     │
            ▼                     ▼
┌───────────────────────┐  ┌───────────────────────┐
│ Products (Port 5002)  │  │ Payments (Port 5003)  │
│ Pure OpenTelemetry    │  │ Native Sentry SDK     │
│ - NO sentry-sdk       │  │ - Traditional Sentry  │
│ - OTLP → Sentry       │  │ - Flask integration   │
│ - FastAPI + SQLite    │  │ - Native spans        │
└───────────────────────┘  └───────────────────────┘
```

## 🔑 Key Differences

### Service 1: API Gateway
- **Approach**: Hybrid (Best of both worlds)
- **SDK**: `sentry-sdk` with `instrumenter="otel"`
- **Benefits**: Full Sentry features + OTel compatibility
- **Use Case**: Services that need Sentry's enhanced features while maintaining OTel standards

### Service 2: Products Service
- **Approach**: Pure OpenTelemetry
- **SDK**: Only OpenTelemetry packages (NO sentry-sdk)
- **Export**: OTLP over HTTP to Sentry's OTLP endpoint
- **Use Case**: Language-agnostic, existing OTel services, avoiding vendor lock-in

### Service 3: Payments Service
- **Approach**: Native Sentry SDK
- **SDK**: Traditional `sentry-sdk`
- **Benefits**: Full Sentry feature set, familiar API
- **Use Case**: Sentry-first applications, maximum feature availability

## 📋 Prerequisites

- Python 3.9+
- Docker & Docker Compose
- Sentry account (free tier works fine)
- curl or HTTP client for testing

## 🚀 Quick Start

### 1. Set Up Sentry Project

1. Sign up at [sentry.io](https://sentry.io) (free account)
2. Create a new Python project named `otlp-demo`
3. Copy your **DSN** (looks like: `https://abc@o123.ingest.sentry.io/456`)

### 2. Configure Environment

```bash
# Copy environment template
cp .env.example .env

# Edit .env with your credentials
nano .env  # or use your preferred editor
```

**Required settings in `.env`:**
```bash
# Your Sentry DSN
SENTRY_DSN=https://your-key@o123.ingest.sentry.io/456

# OTLP endpoint (derived from DSN)
# Format: https://o{org_id}.ingest.sentry.io/api/{project_id}/envelope/
SENTRY_OTLP_ENDPOINT=https://o123.ingest.sentry.io/api/456/envelope/
```

### 3. Start All Services

```bash
# Build and start
docker-compose up --build -d

# Or use Makefile
make up
```

Services will start on:
- **Gateway**: http://localhost:5001
- **Products**: http://localhost:5002
- **Payments**: http://localhost:5003

### 4. Test the Demo

```bash
# Quick health check
make test-health

# Full distributed trace (⭐ THE STAR OF THE SHOW!)
make test-checkout

# Or manually:
curl -X POST http://localhost:5001/api/checkout \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user123",
    "items": [{"product_id": "prod_1", "quantity": 2}],
    "payment_method": "credit_card"
  }'
```

### 5. View in Sentry

1. Go to your Sentry dashboard
2. Click **"Performance"** tab
3. See distributed traces across all 3 services! 🎉

📖 **For detailed setup:** See [SETUP.md](./SETUP.md)

## 🎓 Learning Objectives

After working through this demo, you'll understand:

1. ✅ How to configure Sentry's OTLP endpoint for pure OTel services
2. ✅ Three different instrumentation strategies and when to use each
3. ✅ How trace context propagates across different SDKs
4. ✅ How to implement distributed tracing in microservices
5. ✅ The differences between Sentry SDK and pure OpenTelemetry approaches

## 📁 Project Structure

```
otlp-demo/
├── services/
│   ├── gateway/              # Service 1: Hybrid (Sentry SDK + OTel)
│   │   ├── app.py           # Flask application
│   │   ├── telemetry.py     # ⭐ Hybrid configuration
│   │   ├── requirements.txt  # Includes sentry-sdk[opentelemetry]
│   │   └── Dockerfile
│   │
│   ├── products/             # Service 2: Pure OTel → OTLP
│   │   ├── app.py           # FastAPI application
│   │   ├── telemetry.py     # ⭐ Pure OTel with OTLP exporter
│   │   ├── database.py      # SQLite with sample data
│   │   ├── requirements.txt  # NO sentry-sdk!
│   │   └── Dockerfile
│   │
│   └── payments/             # Service 3: Native Sentry
│       ├── app.py           # Flask application
│       ├── telemetry.py     # ⭐ Traditional Sentry setup
│       ├── requirements.txt  # Only sentry-sdk
│       └── Dockerfile
│
├── demo/
│   ├── requests.http        # HTTP requests for testing
│   └── screenshots/         # Documentation images
│
├── docker-compose.yml       # Orchestrates all 3 services
├── Makefile                 # Convenient commands
├── SETUP.md                # 📖 Detailed setup guide
├── .env.example            # Configuration template
├── .gitignore
└── README.md               # This file
```

## 🔧 Available Commands (Makefile)

```bash
make help          # Show all available commands
make build         # Build Docker images
make up            # Start all services
make down          # Stop all services
make logs          # View logs from all services
make clean         # Stop and remove all data

# Testing commands
make test-health   # Test all health endpoints
make test-products # List products (distributed trace)
make test-checkout # Full checkout flow (all 3 services!)
make test-error    # Trigger error for demo
make demo          # Run complete demo scenario
```

## 🧪 Demo Scenarios

### Scenario 1: Distributed Trace Across All Services

```bash
make test-checkout
```

**What happens:**
1. Gateway receives checkout request
2. Gateway validates products (calls Products service via HTTP)
3. Gateway processes payment (calls Payments service via HTTP)
4. Complete trace appears in Sentry showing all 3 services!

**In Sentry, you'll see:**
- Waterfall view with all spans
- Gateway (Sentry + OTel) - rich context
- Products (Pure OTel) - basic spans with custom attributes
- Payments (Native Sentry) - full Sentry features
- All linked in ONE trace! 🎉

### Scenario 2: Error Tracking

```bash
# Trigger errors in each service
curl http://localhost:5001/api/error  # Gateway
curl http://localhost:5002/api/error/database  # Products
curl http://localhost:5003/api/error  # Payments
```

**Compare in Sentry:**
- **Gateway & Payments**: Full error events with breadcrumbs
- **Products**: Error as span event (less rich, but still traced)

### Scenario 3: Performance Monitoring

```bash
curl "http://localhost:5001/api/slow?delay=5"
```

Watch the slow operation show up in Sentry Performance tab.

### Scenario 4: Search with Database Query

```bash
curl "http://localhost:5001/api/products/search?q=laptop"
```

See automatic SQLite query instrumentation in the Products service.

## 🎯 Key Insights to Observe

### 1. **Unified Traces Across Different SDKs**

Even though each service uses different instrumentation, they all appear in the **same distributed trace**. This is the power of:
- W3C Trace Context (standard propagation)
- Sentry's OTLP support (accepting pure OTel traces)
- Proper span processor configuration

### 2. **Feature Comparison**

| Feature | Gateway (Hybrid) | Products (OTel) | Payments (Native) |
|---------|-----------------|-----------------|-------------------|
| Distributed Tracing | ✅ | ✅ | ✅ |
| Custom Spans | ✅ | ✅ | ✅ |
| Automatic Breadcrumbs | ✅ | ❌ | ✅ |
| Rich Error Context | ✅ | ⚠️ Basic | ✅ |
| User Context | ✅ Easy | ⚠️ Manual | ✅ Easy |
| Vendor Lock-in | ⚠️ Moderate | ❌ None | ✅ Full |

### 3. **OTLP Configuration (Products Service)**

The Products service demonstrates sending to Sentry **without sentry-sdk**:

```python
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter

exporter = OTLPSpanExporter(
    endpoint="https://o{org}.ingest.sentry.io/api/{project}/envelope/",
    headers={"Authorization": f"Bearer {token}"}  # May be optional
)
```

This is **vendor-neutral** - you could switch to any OTLP backend (Jaeger, Tempo, etc.) by changing the endpoint!

## 🐛 Troubleshooting

### No traces in Sentry?

**Check 1: Environment Variables**
```bash
# Verify configuration
docker-compose exec gateway env | grep SENTRY
docker-compose exec products env | grep SENTRY
```

**Check 2: Logs**
```bash
# Look for telemetry initialization
make logs | grep -i "sentry\|otel"
```

**Check 3: OTLP Endpoint**

For Products service, verify the OTLP endpoint format:
```
https://o{ORG_ID}.ingest.sentry.io/api/{PROJECT_ID}/envelope/
```

Extract ORG_ID and PROJECT_ID from your DSN.

### Products service not sending traces?

1. **Try adding auth token**: Set `SENTRY_AUTH_TOKEN` in `.env`
2. **Check region**: Use correct region (us/eu) in OTLP endpoint
3. **View logs**: `make logs-products` to see OTLP errors

### Port conflicts?

Edit `docker-compose.yml` and change port mappings:
```yaml
ports:
  - "6001:5001"  # Use 6001 instead of 5001
```

### Services won't start?

```bash
# Clean rebuild
make clean
make build
make up
```

**Full troubleshooting guide:** See [SETUP.md](./SETUP.md)

## 💼 When to Use Each Approach

### Use **Hybrid (Gateway)** When:
- ✅ You want maximum Sentry features + OTel compatibility
- ✅ Need to communicate with pure OTel services
- ✅ Want automatic breadcrumbs and rich error context
- ✅ Committed to Sentry but need OTel standards

### Use **Pure OTel (Products)** When:
- ✅ You want zero vendor lock-in
- ✅ Already have existing OTel instrumentation
- ✅ Need to support multiple observability backends
- ✅ Working in polyglot environments (Go, Rust, Java, etc.)
- ✅ Organizational policy requires open standards
- ✅ Building open-source projects

### Use **Native Sentry (Payments)** When:
- ✅ Fully committed to Sentry platform
- ✅ Want maximum features with minimal configuration
- ✅ Don't need OTel compatibility
- ✅ Prioritize simplicity and ease of use
- ✅ Want the richest error tracking experience

## 🎁 What This Demo Provides

### For Developers:
- ✅ Complete working examples of all 3 approaches
- ✅ Production-ready configuration patterns
- ✅ Best practices for distributed tracing
- ✅ Real SQLite database with sample data
- ✅ Error scenarios and performance monitoring examples

### For Architects:
- ✅ Comparison of vendor-neutral vs. vendor-specific approaches
- ✅ Migration paths between different instrumentation strategies
- ✅ Understanding of trade-offs for each approach
- ✅ Pattern for mixed instrumentation in microservices

### For Sales/PreSales:
- ✅ Demo showcasing Sentry's OTLP support (key differentiator!)
- ✅ Evidence that customers can avoid vendor lock-in
- ✅ Proof that existing OTel investments are protected
- ✅ Clear value proposition for each instrumentation approach

## 🚀 Next Steps

1. **Run the demo**: Follow the Quick Start guide above
2. **Explore the code**: Read the `telemetry.py` files in each service
3. **Experiment**: Modify spans, add custom attributes, try different scenarios
4. **Extend**: Add your own services, databases, or external APIs

## 📖 Additional Resources

- **Documentation:**
  - [Sentry OpenTelemetry Documentation](https://docs.sentry.io/platforms/python/tracing/instrumentation/opentelemetry/)
  - [OpenTelemetry Python](https://opentelemetry.io/docs/languages/python/)
  - [Sentry OTLP Support Announcement](https://blog.sentry.io/introducing-opentelemetry-support/)

- **Related Files:**
  - [SETUP.md](./SETUP.md) - Detailed setup instructions
  - [demo/requests.http](./demo/requests.http) - HTTP request examples
  - Service READMEs:
    - [Gateway Service](./services/gateway/README.md)
    - [Products Service](./services/products/README.md)
    - [Payments Service](./services/payments/README.md)

## 🙏 Contributing

This demo is designed to be educational and extensible. Feel free to:
- Add more services
- Implement additional OTel instrumentations
- Add more realistic business logic
- Create additional demo scenarios

## 📝 License

This demo is provided as-is for educational purposes.

---

**Built with ❤️ to showcase Sentry's OTLP support and OpenTelemetry compatibility**


