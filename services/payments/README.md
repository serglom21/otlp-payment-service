# Payments Service

## Instrumentation Approach: Native Sentry SDK (Traditional)

This service demonstrates the **traditional Sentry SDK approach** - straightforward, feature-rich, and simple to configure.

## How It Works

### Simple Sentry Initialization

```python
import sentry_sdk
from sentry_sdk.integrations.flask import FlaskIntegration

sentry_sdk.init(
    dsn="your_dsn_here",
    integrations=[FlaskIntegration()],
    traces_sample_rate=1.0,
    send_default_pii=True,
)
```

That's it! Much simpler than OpenTelemetry setup.

### Native Sentry Span API

```python
with sentry_sdk.start_span(op="payment.process", description="Process payment") as span:
    span.set_tag("payment.method", "credit_card")
    span.set_data("amount", 99.99)
    # ... process payment ...
```

### Automatic Features

✅ **Automatic Breadcrumbs** - Activity log before errors  
✅ **Request Data** - Headers, body, query params captured automatically  
✅ **User Context** - Easy user tracking with `sentry_sdk.set_user()`  
✅ **Flask Integration** - Automatic transaction creation for routes  
✅ **Error Grouping** - Smart error grouping and fingerprinting  

## Key Files

- **`telemetry.py`** - Simple Sentry SDK initialization
- **`app.py`** - Flask app with native Sentry spans
- **`requirements.txt`** - Just sentry-sdk, no OTel packages
- **`Dockerfile`** - Container configuration

## Benefits of This Approach

✅ **Simple configuration** - Minimal code required  
✅ **Full Sentry features** - Get everything Sentry offers  
✅ **Automatic instrumentation** - Flask integration handles most things  
✅ **Rich error context** - Breadcrumbs, user data, request info automatic  
✅ **Easy to maintain** - Straightforward, well-documented API  

## What You Get (vs. Pure OTel)

### Automatic Features:
- ✅ **Breadcrumbs** - Activity log automatically captured
- ✅ **User Context** - Simple API for user tracking
- ✅ **Request Data** - Headers, body, cookies captured
- ✅ **Error Grouping** - Smart error fingerprinting
- ✅ **Release Tracking** - Deploy notifications and suspect commits
- ✅ **Performance Monitoring** - Automatic performance insights

### Sentry-Specific APIs:
- `sentry_sdk.set_user()` - Set user context
- `sentry_sdk.add_breadcrumb()` - Manual breadcrumbs
- `sentry_sdk.set_tag()` - Add tags to events
- `sentry_sdk.set_context()` - Add custom context
- `sentry_sdk.capture_message()` - Log messages to Sentry
- `sentry_sdk.capture_exception()` - Capture exceptions

## Endpoints

- `GET /health` - Health check
- `POST /api/payments/process` - Process payment (main demo endpoint)
- `POST /api/payments/refund` - Process refund
- `GET /api/payments/status/<id>` - Check payment status
- `GET /api/error` - Trigger error (demonstrates rich error capture)
- `GET /api/slow?delay=<seconds>` - Simulate slow operation

## Key Features Demonstrated

### 1. User Context
```python
sentry_sdk.set_user({
    "id": "user123",
    "email": "user@example.com",
    "username": "john_doe"
})
```

### 2. Breadcrumbs
```python
sentry_sdk.add_breadcrumb(
    message="Processing payment",
    category="payment",
    level="info",
    data={"amount": 99.99}
)
```

### 3. Custom Spans
```python
with sentry_sdk.start_span(op="payment.gateway") as span:
    span.set_tag("gateway", "stripe")
    span.set_data("amount", 99.99)
    # ... process payment ...
```

### 4. Error Capture
```python
try:
    # ... code ...
except Exception as e:
    sentry_sdk.capture_exception(e)
    # Exception captured with full context!
```

## Running Locally

```bash
# Install dependencies
pip install -r requirements.txt

# Set environment variables
export SENTRY_DSN="your_dsn_here"
export SENTRY_ENVIRONMENT="development"
export SENTRY_RELEASE="1.0.0"

# Run the service
python app.py
```

## What to Look For in Sentry

When you make requests to this service, you'll see:

1. **Rich Error Events** - Not just span errors, but full Sentry error events
2. **Breadcrumbs** - Activity log showing what happened before an error
3. **User Context** - User information attached to errors and transactions
4. **Request Data** - Full request details (headers, body, etc.)
5. **Performance Monitoring** - Automatic transaction and span tracking
6. **Tags and Context** - Custom metadata you set

## When to Use This Approach

✅ Committed to Sentry as your primary observability platform  
✅ Want maximum features with minimum configuration  
✅ Don't need OpenTelemetry compatibility  
✅ Prioritize simplicity and ease of use  
✅ Want rich error tracking out of the box  

## Trade-offs vs. OpenTelemetry

### Advantages:
- ✅ Simpler setup
- ✅ More Sentry features
- ✅ Better error context
- ✅ Automatic breadcrumbs

### Disadvantages:
- ❌ Vendor lock-in to Sentry
- ❌ No multi-backend support
- ❌ Less portable across languages
- ❌ Not standards-based

## Payment Simulation

The `/api/payments/process` endpoint simulates realistic payment processing:

1. **Validation** - Checks amount and payment method
2. **Fraud Detection** - 10% chance of flagging high-value transactions
3. **Gateway Processing** - 5% chance of decline (for demo)
4. **Success/Failure** - Returns transaction ID or error

All steps are traced with Sentry spans and breadcrumbs!




