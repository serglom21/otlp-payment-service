# Quick Reference - Sentry OTLP Demo

## 🎯 Three Instrumentation Approaches

| Service | Approach | Key Feature | File to Read |
|---------|----------|-------------|--------------|
| **Gateway (5001)** | Sentry SDK + OTel | Hybrid: Best of both worlds | `services/gateway/telemetry.py` |
| **Products (5002)** | Pure OTel → OTLP | Vendor-neutral, no sentry-sdk | `services/products/telemetry.py` |
| **Payments (5003)** | Native Sentry | Traditional, feature-rich | `services/payments/telemetry.py` |

## ⚡ Quick Commands

```bash
# Start everything
make up

# Test distributed trace (THE STAR!)
make test-checkout

# View logs
make logs

# Stop everything
make down
```

## 🔑 Configuration (in `.env`)

```bash
# Required:
SENTRY_DSN=https://key@o123.ingest.sentry.io/456

# For Products service (Pure OTel):
SENTRY_OTLP_ENDPOINT=https://o123.ingest.sentry.io/api/456/envelope/
```

## 🧪 Key Demo URLs

```bash
# Full distributed trace (all 3 services!)
curl -X POST http://localhost:5001/api/checkout \
  -H "Content-Type: application/json" \
  -d '{"user_id":"user123","items":[{"product_id":"prod_1","quantity":2}],"payment_method":"credit_card"}'

# List products (Gateway → Products)
curl http://localhost:5001/api/products

# Trigger error
curl http://localhost:5001/api/error

# Performance test
curl "http://localhost:5001/api/slow?delay=3"
```

## 📊 What to Look for in Sentry

### Performance Tab:
- Click on `POST /api/checkout`
- See waterfall with all 3 services
- Gateway → Products → Payments
- All different instrumentation, same trace! 🎉

### Issues Tab:
- Errors from all services
- Compare error richness:
  - Gateway & Payments: Full breadcrumbs
  - Products: Basic span errors

## 🎓 Key Code Patterns

### Gateway (Hybrid):
```python
# services/gateway/telemetry.py
sentry_sdk.init(instrumenter="otel")  # ← Key line!
provider.add_span_processor(SentrySpanProcessor())
set_global_textmap(SentryPropagator())
```

### Products (Pure OTel):
```python
# services/products/telemetry.py
# NO sentry_sdk import!
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter

exporter = OTLPSpanExporter(
    endpoint="https://o{org}.ingest.sentry.io/api/{project}/envelope/"
)
```

### Payments (Native Sentry):
```python
# services/payments/telemetry.py
sentry_sdk.init(
    dsn=dsn,
    integrations=[FlaskIntegration()],
    traces_sample_rate=1.0
)
```

## 🐛 Quick Troubleshooting

| Problem | Solution |
|---------|----------|
| No traces in Sentry | Check `.env` has correct DSN and OTLP endpoint |
| Products not sending | Add `SENTRY_AUTH_TOKEN` to `.env` |
| Port conflicts | Edit `docker-compose.yml` ports |
| Build errors | Run `make clean && make build` |

## 📁 File Count

- **3 Services** with complete implementations
- **20+ files** including Dockerfiles, READMEs, configs
- **100+ test requests** in `demo/requests.http`
- **Full Docker Compose** orchestration
- **Makefile** with 15+ commands

## 💡 Value Proposition

### For Customers Concerned About Lock-in:
> "You can use pure OpenTelemetry (Products service) and send to Sentry via OTLP. No vendor-specific code. Switch backends anytime by changing the endpoint."

### For Existing OTel Users:
> "Already instrumented with OTel? Just point your OTLP exporter to Sentry. Zero code changes needed."

### For Maximum Features:
> "Use Sentry SDK (Gateway/Payments) for full features: breadcrumbs, user context, release tracking, suspect commits."

## 🚀 Demo Flow

1. **Start services**: `make up`
2. **Run checkout**: `make test-checkout`
3. **Open Sentry**: Go to Performance tab
4. **Find trace**: Look for `POST /api/checkout`
5. **Explore**: Click to see all 3 services in one trace!
6. **Compare**: Notice different richness from each service
7. **Trigger error**: `make test-error`
8. **Check Issues**: See how errors are captured differently

## 📖 Documentation

- **README.md** - Overview and quick start
- **SETUP.md** - Detailed setup guide (👈 READ THIS FIRST!)
- **demo/requests.http** - All test requests
- **services/*/README.md** - Per-service documentation
- **This file** - Quick reference

---

**Need help?** See SETUP.md for detailed troubleshooting!




