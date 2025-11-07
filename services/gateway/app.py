"""
API Gateway Service
===================

This is the entry point for all user requests.
Uses Sentry SDK + OpenTelemetry (hybrid approach).

Features demonstrated:
- Automatic instrumentation of HTTP endpoints (via FlaskInstrumentor)
- Custom spans for business logic
- Distributed tracing to Products and Payments services
- Error capture with trace context
- Span attributes for metadata
"""

import os
import logging
import time
from typing import Dict, Any, Optional

from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
import requests
import sentry_sdk
from opentelemetry import trace as otel_trace

# Import our telemetry configuration
from telemetry import init_telemetry, get_tracer

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create Flask app
app = Flask(__name__)

# Enable CORS for frontend access
# This allows the frontend (port 5000) to make requests to the Gateway (port 5001)
CORS(app, resources={
    r"/api/*": {
        "origins": [
            "http://localhost:5000",  # Vite dev server
            "http://127.0.0.1:5000",
        ],
        "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization", "sentry-trace", "baggage", "traceparent"],
        "expose_headers": ["sentry-trace", "baggage", "traceparent"],
        "supports_credentials": True,
    }
})

# Service URLs from environment
PRODUCTS_URL = os.getenv("PRODUCTS_URL", "http://localhost:5002")
PAYMENTS_URL = os.getenv("PAYMENTS_URL", "http://localhost:5003")

# Initialize telemetry AFTER creating the app (to instrument it properly)
init_telemetry("gateway-service", flask_app=app)

# Get tracer for creating custom spans
tracer = get_tracer(__name__)


# =============================================================================
# Debug Helper for Trace Context
# =============================================================================

@app.before_request
def log_trace_context():
    """Log incoming trace headers for debugging."""
    logger.debug("=" * 80)
    logger.debug(f"📥 INCOMING REQUEST: {request.method} {request.path}")
    
    # Log all incoming headers related to tracing
    trace_headers = {
        'sentry-trace': request.headers.get('sentry-trace'),
        'baggage': request.headers.get('baggage'),
        'traceparent': request.headers.get('traceparent'),
        'tracestate': request.headers.get('tracestate'),
    }
    
    for header, value in trace_headers.items():
        if value:
            logger.debug(f"  {header}: {value}")
    
    # Log current span context
    current_span = otel_trace.get_current_span()
    if current_span and current_span.get_span_context().is_valid:
        span_ctx = current_span.get_span_context()
        trace_id = format(span_ctx.trace_id, '032x')
        span_id = format(span_ctx.span_id, '016x')
        logger.debug(f"  🔗 Current OTel Trace ID: {trace_id}")
        logger.debug(f"  🔗 Current OTel Span ID: {span_id}")
    else:
        logger.debug("  ⚠️  No valid span context found!")
    
    logger.debug("=" * 80)


# =============================================================================
# Health Check Endpoint
# =============================================================================

@app.route("/health", methods=["GET"])
def health_check():
    """Simple health check - won't create complex traces."""
    return jsonify({
        "status": "healthy",
        "service": "gateway",
        "version": os.getenv("SENTRY_RELEASE", "1.0.0")
    }), 200


# =============================================================================
# Product Endpoints (proxies to Products service)
# =============================================================================

@app.route("/api/products", methods=["GET"])
def get_products():
    """
    Get all products - demonstrates distributed tracing.
    
    This will:
    1. Automatically create a span for the incoming request (FlaskInstrumentor)
    2. Automatically create a span for the outgoing request (RequestsInstrumentor)
    3. Propagate trace context to the Products service
    """
    
    # The Flask instrumentation automatically creates a span for this request
    # Let's add some custom attributes to it
    with tracer.start_as_current_span("gateway.get_products") as span:
        span.set_attribute("operation", "list_products")
        span.set_attribute("products.url", PRODUCTS_URL)
        
        try:
            # This outgoing request will automatically:
            # 1. Create a span (RequestsInstrumentor)
            # 2. Propagate trace context via headers
            logger.info(f"Fetching products from {PRODUCTS_URL}")
            logger.debug(f"📤 Making outgoing request to Products service")
            response = requests.get(
                f"{PRODUCTS_URL}/api/products",
                timeout=5
            )
            logger.debug(f"📥 Response from Products: status={response.status_code}")
            
            span.set_attribute("http.status_code", response.status_code)
            span.set_attribute("products.count", len(response.json().get("products", [])))
            
            return jsonify(response.json()), response.status_code
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching products: {e}")
            span.set_attribute("error", True)
            span.set_attribute("error.message", str(e))
            
            # Capture exception in Sentry with full trace context
            sentry_sdk.capture_exception(e)
            
            return jsonify({
                "error": "Failed to fetch products",
                "details": str(e)
            }), 500


@app.route("/api/products/<product_id>", methods=["GET"])
def get_product(product_id: str):
    """Get a specific product by ID."""
    
    with tracer.start_as_current_span("gateway.get_product") as span:
        span.set_attribute("product.id", product_id)
        
        try:
            logger.info(f"Fetching product {product_id}")
            response = requests.get(
                f"{PRODUCTS_URL}/api/products/{product_id}",
                timeout=5
            )
            
            span.set_attribute("http.status_code", response.status_code)
            
            return jsonify(response.json()), response.status_code
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching product {product_id}: {e}")
            span.set_attribute("error", True)
            sentry_sdk.capture_exception(e)
            
            return jsonify({
                "error": f"Failed to fetch product {product_id}",
                "details": str(e)
            }), 500


@app.route("/api/products/search", methods=["GET"])
def search_products():
    """
    Search products - demonstrates query parameters in spans.
    """
    query = request.args.get("q", "")
    
    with tracer.start_as_current_span("gateway.search_products") as span:
        span.set_attribute("search.query", query)
        
        try:
            logger.info(f"Searching products with query: {query}")
            response = requests.get(
                f"{PRODUCTS_URL}/api/products/search",
                params={"q": query},
                timeout=5
            )
            
            results = response.json()
            span.set_attribute("search.results_count", len(results.get("products", [])))
            
            return jsonify(results), response.status_code
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error searching products: {e}")
            span.set_attribute("error", True)
            sentry_sdk.capture_exception(e)
            
            return jsonify({
                "error": "Failed to search products",
                "details": str(e)
            }), 500


# =============================================================================
# Checkout Flow - Multi-Service Distributed Trace
# =============================================================================

@app.route("/api/checkout", methods=["POST"])
def checkout():
    """
    Complete checkout flow - creates a complex distributed trace.
    
    Flow:
    1. Validate request
    2. Check product availability (Products service)
    3. Process payment (Payments service)
    4. Return confirmation
    
    This demonstrates a complete distributed trace across all 3 services!
    """
    
    data = request.get_json()
    
    with tracer.start_as_current_span("gateway.checkout") as checkout_span:
        # Add user context to Sentry
        user_id = data.get("user_id")
        if user_id:
            sentry_sdk.set_user({"id": user_id})
            checkout_span.set_attribute("user.id", user_id)
        
        items = data.get("items", [])
        payment_method = data.get("payment_method", "credit_card")
        
        checkout_span.set_attribute("checkout.items_count", len(items))
        checkout_span.set_attribute("checkout.payment_method", payment_method)
        
        try:
            # STEP 1: Validate products
            with tracer.start_as_current_span("gateway.validate_products") as validate_span:
                validate_span.set_attribute("products.count", len(items))
                
                for item in items:
                    product_id = item.get("product_id")
                    quantity = item.get("quantity", 1)
                    
                    logger.info(f"Validating product {product_id}")
                    
                    # Check if product exists
                    response = requests.get(
                        f"{PRODUCTS_URL}/api/products/{product_id}",
                        timeout=5
                    )
                    
                    if response.status_code != 200:
                        raise ValueError(f"Product {product_id} not found")
            
            # STEP 2: Calculate total (simulate some processing)
            with tracer.start_as_current_span("gateway.calculate_total") as calc_span:
                time.sleep(0.1)  # Simulate calculation
                total_amount = sum(item.get("quantity", 1) * 29.99 for item in items)
                calc_span.set_attribute("checkout.total_amount", total_amount)
                logger.info(f"Total amount: ${total_amount}")
            
            # STEP 3: Process payment
            with tracer.start_as_current_span("gateway.process_payment") as payment_span:
                payment_span.set_attribute("payment.amount", total_amount)
                payment_span.set_attribute("payment.method", payment_method)
                
                logger.info(f"Processing payment of ${total_amount}")
                
                payment_response = requests.post(
                    f"{PAYMENTS_URL}/api/payments/process",
                    json={
                        "amount": total_amount,
                        "method": payment_method,
                        "user_id": user_id
                    },
                    timeout=10
                )
                
                if payment_response.status_code != 200:
                    raise Exception("Payment processing failed")
                
                payment_data = payment_response.json()
                payment_span.set_attribute("payment.transaction_id", 
                                          payment_data.get("transaction_id"))
            
            # Success!
            checkout_span.set_attribute("checkout.status", "success")
            
            # Get trace ID from span context
            from opentelemetry import trace as otel_trace
            span_context = otel_trace.get_current_span().get_span_context()
            trace_id = format(span_context.trace_id, '032x') if span_context.is_valid else None
            
            return jsonify({
                "status": "success",
                "message": "Checkout completed successfully",
                "order_id": payment_data.get("transaction_id"),
                "transaction_id": payment_data.get("transaction_id"),
                "trace_id": trace_id,
                "total": total_amount,
                "total_amount": total_amount,
                "payment_status": "approved",
                "items_count": len(items)
            }), 200
            
        except Exception as e:
            logger.error(f"Checkout failed: {e}")
            checkout_span.set_attribute("checkout.status", "failed")
            checkout_span.set_attribute("error", True)
            checkout_span.set_attribute("error.message", str(e))
            
            # Capture exception with full context
            sentry_sdk.capture_exception(e)
            
            return jsonify({
                "status": "error",
                "message": "Checkout failed",
                "error": str(e)
            }), 500


# =============================================================================
# Error Demonstration Endpoints
# =============================================================================

@app.route("/api/error", methods=["GET"])
def trigger_error():
    """Deliberately trigger an error to demonstrate error tracking."""
    
    with tracer.start_as_current_span("gateway.trigger_error") as span:
        span.set_attribute("intentional_error", True)
        
        # This error will be captured by Sentry with full trace context
        raise ValueError("This is an intentional error for demonstration")


@app.route("/api/slow", methods=["GET"])
def slow_endpoint():
    """Simulate a slow endpoint to demonstrate performance monitoring."""
    
    with tracer.start_as_current_span("gateway.slow_operation") as span:
        delay = float(request.args.get("delay", "2.0"))
        span.set_attribute("delay.seconds", delay)
        
        logger.info(f"Simulating slow operation ({delay}s)")
        time.sleep(delay)
        
        return jsonify({
            "message": f"Completed after {delay} seconds",
            "status": "success"
        }), 200


# =============================================================================
# Application Entry Point
# =============================================================================

if __name__ == "__main__":
    port = int(os.getenv("PORT", "5001"))
    debug = os.getenv("DEBUG", "false").lower() == "true"
    
    logger.info("=" * 60)
    logger.info("🚀 Starting API Gateway Service")
    logger.info(f"   Port: {port}")
    logger.info(f"   Debug: {debug}")
    logger.info(f"   Products URL: {PRODUCTS_URL}")
    logger.info(f"   Payments URL: {PAYMENTS_URL}")
    logger.info("=" * 60)
    
    app.run(host="0.0.0.0", port=port, debug=debug)


