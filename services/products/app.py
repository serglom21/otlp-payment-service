"""
Products Service
================

This service uses PURE OPENTELEMETRY (No Sentry SDK!)

Demonstrates:
- FastAPI with OpenTelemetry auto-instrumentation
- SQLite database operations with automatic tracing
- Custom spans for business logic
- OTLP export to Sentry (vendor-neutral approach)
- Manual span attributes and events

⚠️ Notice: No sentry_sdk imports anywhere!
"""

import os
import logging
import time
from typing import List, Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry import trace
from opentelemetry.trace import Status, StatusCode

# Import our modules
from telemetry import init_telemetry, get_tracer, add_span_attributes
from database import (
    init_database,
    get_all_products,
    get_product_by_id,
    search_products,
    get_products_by_category,
    update_product_stock
)

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize telemetry FIRST (before creating the app)
init_telemetry("products-service")

# Create FastAPI app
app = FastAPI(
    title="Products Service",
    description="Product catalog service instrumented with pure OpenTelemetry",
    version=os.getenv("SENTRY_RELEASE", "1.0.0")
)

# Get tracer for custom spans
tracer = get_tracer(__name__)


# =============================================================================
# CORS Configuration - Must be FIRST middleware!
# =============================================================================

# Configure CORS to allow frontend direct access
# This MUST be added BEFORE other middleware to handle OPTIONS preflight requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5000",  # Vite dev server
        "http://127.0.0.1:5000",
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["*"],
)


# =============================================================================
# Debug Middleware for Trace Context
# =============================================================================

@app.middleware("http")
async def log_trace_context(request, call_next):
    """Log incoming trace headers for debugging."""
    logger.debug("=" * 80)
    logger.debug(f"📥 PRODUCTS INCOMING REQUEST: {request.method} {request.url.path}")
    
    # Log ALL incoming headers to see what we're actually receiving
    logger.debug(f"  ALL HEADERS: {dict(request.headers)}")
    
    # Log all trace-related headers
    trace_headers = {
        'traceparent': request.headers.get('traceparent'),
        'tracestate': request.headers.get('tracestate'),
        'sentry-trace': request.headers.get('sentry-trace'),
        'baggage': request.headers.get('baggage'),
    }
    
    for header, value in trace_headers.items():
        if value:
            logger.debug(f"  {header}: {value}")
        else:
            logger.debug(f"  {header}: ❌ MISSING!")
    
    # Log current span context
    current_span = trace.get_current_span()
    if current_span and current_span.get_span_context().is_valid:
        span_ctx = current_span.get_span_context()
        trace_id = format(span_ctx.trace_id, '032x')
        span_id = format(span_ctx.span_id, '016x')
        logger.debug(f"  🔗 Current OTel Trace ID: {trace_id}")
        logger.debug(f"  🔗 Current OTel Span ID: {span_id}")
        
        # Check if trace ID matches the sentry-trace header
        sentry_trace = request.headers.get('sentry-trace')
        if sentry_trace:
            expected_trace_id = sentry_trace.split('-')[0]
            if expected_trace_id != trace_id:
                logger.error(f"  ⚠️⚠️⚠️ TRACE ID MISMATCH!")
                logger.error(f"    Expected (from sentry-trace): {expected_trace_id}")
                logger.error(f"    Got (OTel context): {trace_id}")
    else:
        logger.debug("  ⚠️  No valid span context found!")
    
    logger.debug("=" * 80)
    
    response = await call_next(request)
    return response


# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    """Initialize database when the service starts."""
    logger.info("🚀 Starting Products Service")
    logger.info("   Instrumentation: Pure OpenTelemetry + OTLP")
    logger.info("   No sentry-sdk dependency!")
    
    # Initialize database
    init_database()
    
    logger.info("✅ Products Service ready")


# Apply FastAPI instrumentation
# This automatically creates spans for all HTTP requests
FastAPIInstrumentor.instrument_app(app)
logger.info("✅ FastAPI auto-instrumentation enabled")


# =============================================================================
# Health Check Endpoint
# =============================================================================

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "products",
        "version": os.getenv("SENTRY_RELEASE", "1.0.0"),
        "instrumentation": "pure-opentelemetry"
    }


# =============================================================================
# Product Endpoints
# =============================================================================

@app.get("/api/products")
async def list_products(category: Optional[str] = None):
    """
    List all products or filter by category.
    
    The FastAPI instrumentation automatically creates a span for this endpoint.
    Database queries are automatically traced by SQLite3Instrumentor.
    """
    
    # Create a custom span for business logic
    with tracer.start_as_current_span("products.list") as span:
        # Add attributes to the span
        span.set_attribute("products.filtered", category is not None)
        if category:
            span.set_attribute("products.category", category)
        
        try:
            if category:
                logger.info(f"Fetching products in category: {category}")
                products = get_products_by_category(category)
            else:
                logger.info("Fetching all products")
                products = get_all_products()
            
            # Add result metadata to span
            span.set_attribute("products.count", len(products))
            
            # Record a span event (like a log entry within the span)
            span.add_event(
                "products_fetched",
                attributes={
                    "count": len(products),
                    "category": category or "all"
                }
            )
            
            return {
                "products": products,
                "count": len(products),
                "category": category
            }
            
        except Exception as e:
            logger.error(f"Error fetching products: {e}")
            
            # Mark span as error
            span.set_status(Status(StatusCode.ERROR, str(e)))
            span.record_exception(e)  # Record exception in span
            
            raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/products/{product_id}")
async def get_product(product_id: str):
    """
    Get a specific product by ID.
    
    Demonstrates:
    - Custom span with product_id attribute
    - Error handling with span status
    - 404 handling
    """
    
    with tracer.start_as_current_span("products.get_by_id") as span:
        span.set_attribute("product.id", product_id)
        
        logger.info(f"Fetching product: {product_id}")
        
        try:
            product = get_product_by_id(product_id)
            
            if not product:
                logger.warning(f"Product not found: {product_id}")
                span.set_attribute("product.found", False)
                span.set_status(Status(StatusCode.ERROR, "Product not found"))
                
                raise HTTPException(
                    status_code=404,
                    detail=f"Product {product_id} not found"
                )
            
            span.set_attribute("product.found", True)
            span.set_attribute("product.name", product["name"])
            span.set_attribute("product.price", product["price"])
            
            return {
                "product": product
            }
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error fetching product {product_id}: {e}")
            span.set_status(Status(StatusCode.ERROR, str(e)))
            span.record_exception(e)
            raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/products/search")
async def search_products_endpoint(q: str = Query(..., min_length=1)):
    """
    Search products by name, description, or category.
    
    Demonstrates:
    - Query parameter handling
    - Search query tracing
    - Simulated slow query for performance monitoring
    """
    
    with tracer.start_as_current_span("products.search") as span:
        span.set_attribute("search.query", q)
        span.set_attribute("search.query_length", len(q))
        
        logger.info(f"Searching products with query: {q}")
        
        try:
            # Simulate processing time for complex searches
            if len(q) > 10:
                with tracer.start_as_current_span("products.complex_search") as search_span:
                    search_span.set_attribute("search.type", "complex")
                    time.sleep(0.5)  # Simulate slow search
            
            results = search_products(q)
            
            span.set_attribute("search.results_count", len(results))
            span.add_event(
                "search_completed",
                attributes={
                    "query": q,
                    "results": len(results)
                }
            )
            
            return {
                "products": results,
                "count": len(results),
                "query": q
            }
            
        except Exception as e:
            logger.error(f"Error searching products: {e}")
            span.set_status(Status(StatusCode.ERROR, str(e)))
            span.record_exception(e)
            raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/products/category/{category}")
async def get_by_category(category: str):
    """
    Get products by category.
    """
    
    with tracer.start_as_current_span("products.get_by_category") as span:
        span.set_attribute("product.category", category)
        
        try:
            products = get_products_by_category(category)
            span.set_attribute("products.count", len(products))
            
            return {
                "products": products,
                "count": len(products),
                "category": category
            }
            
        except Exception as e:
            logger.error(f"Error fetching products by category: {e}")
            span.set_status(Status(StatusCode.ERROR, str(e)))
            span.record_exception(e)
            raise HTTPException(status_code=500, detail=str(e))


# =============================================================================
# Inventory Management (for checkout flow)
# =============================================================================

@app.post("/api/products/{product_id}/reserve")
async def reserve_product(product_id: str, quantity: int = 1):
    """
    Reserve product inventory (simulated checkout step).
    
    Demonstrates:
    - POST endpoint tracing
    - Business transaction tracking
    - Success/failure status
    """
    
    with tracer.start_as_current_span("products.reserve") as span:
        add_span_attributes(
            span,
            product_id=product_id,
            quantity=quantity,
            operation="reserve"
        )
        
        logger.info(f"Reserving {quantity}x {product_id}")
        
        try:
            # Check if product exists
            product = get_product_by_id(product_id)
            if not product:
                span.set_status(Status(StatusCode.ERROR, "Product not found"))
                raise HTTPException(status_code=404, detail="Product not found")
            
            # Check stock availability
            if product["stock"] < quantity:
                span.set_attribute("inventory.sufficient", False)
                span.set_status(Status(StatusCode.ERROR, "Insufficient stock"))
                
                raise HTTPException(
                    status_code=400,
                    detail=f"Insufficient stock. Available: {product['stock']}, Requested: {quantity}"
                )
            
            # Reserve (decrease stock)
            success = update_product_stock(product_id, -quantity)
            
            if not success:
                span.set_status(Status(StatusCode.ERROR, "Failed to reserve"))
                raise HTTPException(status_code=500, detail="Failed to reserve product")
            
            span.set_attribute("inventory.sufficient", True)
            span.set_attribute("reservation.status", "success")
            
            return {
                "status": "reserved",
                "product_id": product_id,
                "quantity": quantity,
                "remaining_stock": product["stock"] - quantity
            }
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error reserving product: {e}")
            span.set_status(Status(StatusCode.ERROR, str(e)))
            span.record_exception(e)
            raise HTTPException(status_code=500, detail=str(e))


# =============================================================================
# Error Demonstration Endpoints
# =============================================================================

@app.get("/api/error/database")
async def trigger_database_error():
    """
    Trigger a database error to demonstrate error tracing.
    """
    
    with tracer.start_as_current_span("products.trigger_error") as span:
        span.set_attribute("error.intentional", True)
        span.set_attribute("error.type", "database")
        
        try:
            # Execute invalid SQL to trigger an error
            with tracer.start_as_current_span("database.invalid_query") as db_span:
                import sqlite3
                conn = sqlite3.connect("/tmp/products.db")
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM nonexistent_table")
                
        except Exception as e:
            logger.error(f"Database error (intentional): {e}")
            span.set_status(Status(StatusCode.ERROR, str(e)))
            span.record_exception(e)
            
            # In pure OTel, errors are recorded as span events
            # They don't automatically create Sentry error events like sentry-sdk
            raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")


@app.get("/api/slow")
async def slow_query(delay: float = 2.0):
    """
    Simulate a slow database query.
    Demonstrates performance monitoring with spans.
    """
    
    with tracer.start_as_current_span("products.slow_query") as span:
        span.set_attribute("query.delay_seconds", delay)
        span.set_attribute("query.type", "slow")
        
        logger.info(f"Simulating slow query ({delay}s)")
        
        with tracer.start_as_current_span("database.slow_operation") as db_span:
            db_span.set_attribute("operation", "complex_aggregation")
            time.sleep(delay)
        
        # Fetch actual data after the delay
        products = get_all_products()
        
        return {
            "message": f"Query completed after {delay} seconds",
            "products_count": len(products),
            "delay": delay
        }


# =============================================================================
# Application Entry Point
# =============================================================================

if __name__ == "__main__":
    import uvicorn
    
    port = int(os.getenv("PORT", "5002"))
    
    logger.info("=" * 60)
    logger.info("🚀 Starting Products Service")
    logger.info(f"   Port: {port}")
    logger.info(f"   Instrumentation: Pure OpenTelemetry")
    logger.info(f"   OTLP Endpoint: {os.getenv('SENTRY_OTLP_ENDPOINT', 'Not configured')}")
    logger.info("=" * 60)
    
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=port,
        log_level="info",
        reload=os.getenv("DEBUG", "false").lower() == "true"
    )



