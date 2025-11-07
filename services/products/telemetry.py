"""
Products Service Telemetry Configuration
=========================================

This service uses PURE OPENTELEMETRY (No Sentry SDK!)

Key concept: This demonstrates vendor neutrality. We use ONLY OpenTelemetry
packages and export traces via OTLP to Sentry's OTLP endpoint.

This approach is ideal for:
  - Customers who want to avoid vendor lock-in
  - Polyglot environments (same approach works in any language)
  - Services already instrumented with OpenTelemetry
  - Organizations with "open standards only" policies

Configuration Steps:
1. Set up OpenTelemetry TracerProvider with Resource attributes
2. Configure OTLPSpanExporter pointing to Sentry's OTLP endpoint
3. Add BatchSpanProcessor with the OTLP exporter
4. Set up trace propagation (W3C Trace Context)
5. Auto-instrument FastAPI and SQLite

⚠️ Important: NO sentry-sdk import anywhere in this file!
"""

import os
import logging
from typing import Optional

from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.sdk.resources import Resource, SERVICE_NAME, SERVICE_VERSION
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.sqlite3 import SQLite3Instrumentor
from opentelemetry.propagate import set_global_textmap
from opentelemetry.trace.propagation.tracecontext import TraceContextTextMapPropagator

logger = logging.getLogger(__name__)


def init_telemetry(service_name: str = "products-service") -> None:
    """
    Initialize Pure OpenTelemetry with OTLP export to Sentry.
    
    This is the PURE OTEL APPROACH:
    - No sentry-sdk dependency
    - Uses standard OpenTelemetry packages
    - Exports to Sentry via OTLP protocol
    - Vendor-neutral and portable
    """
    
    # Get configuration from environment
    otlp_endpoint = os.getenv("SENTRY_OTLP_ENDPOINT")
    sentry_public_key = os.getenv("SENTRY_PUBLIC_KEY", "")
    environment = os.getenv("SENTRY_ENVIRONMENT", "development")
    release = os.getenv("SENTRY_RELEASE", "unknown")
    debug = os.getenv("DEBUG", "false").lower() == "true"
    
    if not otlp_endpoint:
        logger.warning("SENTRY_OTLP_ENDPOINT not set. Telemetry will not be exported.")
        logger.warning("Traces will be generated but not sent anywhere.")
        # Continue anyway for local development/testing
    
    logger.info("=" * 60)
    logger.info(f"Initializing Pure OpenTelemetry for {service_name}")
    logger.info(f"  - OTLP Endpoint: {otlp_endpoint}")
    logger.info(f"  - Environment: {environment}")
    logger.info(f"  - Release: {release}")
    logger.info("=" * 60)
    
    # STEP 1: Create Resource with service identification
    # ====================================================
    # Resource attributes help identify this service in Sentry and other backends
    # These map to Sentry concepts:
    #   - service.name → Service name in Sentry
    #   - service.version → Release version
    #   - deployment.environment → Environment (dev/staging/prod)
    resource = Resource.create({
        SERVICE_NAME: service_name,
        SERVICE_VERSION: release,
        "deployment.environment": environment,
        "service.namespace": "otlp-demo",
        # Additional semantic conventions
        "telemetry.sdk.name": "opentelemetry",
        "telemetry.sdk.language": "python",
    })
    
    logger.info("✅ Resource attributes configured")
    
    # STEP 2: Create TracerProvider with the Resource
    # ================================================
    provider = TracerProvider(resource=resource)
    
    # STEP 3: Configure OTLP Exporter to Sentry's OTLP endpoint
    # ===========================================================
    # This is THE KEY CONFIGURATION!
    # 
    # Sentry's OTLP endpoint format:
    #   https://o{org_id}.ingest.sentry.io/api/{project_id}/envelope/
    #
    # Alternative formats that may work:
    #   - https://o{org_id}.ingest.sentry.io/api/{project_id}/otlp/v1/traces
    #   - Check Sentry docs for the exact endpoint for your region
    #
    # Authentication options:
    #   1. Via DSN in the endpoint URL (some configurations)
    #   2. Via Authorization header with auth token
    #   3. Via sentry_key parameter
    
    if otlp_endpoint:
        # Build headers for authentication
        # Following official Sentry OTLP docs: https://docs.sentry.io/concepts/otlp/
        headers = {}
        
        # Sentry OTLP uses x-sentry-auth header with public key from DSN
        if sentry_public_key:
            headers["x-sentry-auth"] = f"sentry sentry_key={sentry_public_key}"
            logger.info(f"  - Using x-sentry-auth header with public key: {sentry_public_key}")
        
        # Create OTLP exporter
        logger.info("Configuring OTLPSpanExporter")
        logger.info(f"  - Endpoint: {otlp_endpoint}")
        
        otlp_exporter = OTLPSpanExporter(
            endpoint=otlp_endpoint,
            headers=headers if headers else None,
            # Timeout for export operations
            timeout=10,
        )
        
        # STEP 4: Add BatchSpanProcessor
        # ================================
        # BatchSpanProcessor batches spans and exports them asynchronously
        # This is more efficient than exporting each span individually
        logger.info("Adding BatchSpanProcessor with OTLP exporter")
        
        span_processor = BatchSpanProcessor(
            otlp_exporter,
            # Max queue size before dropping spans
            max_queue_size=2048,
            # Max batch size for export
            max_export_batch_size=512,
            # Export timeout
            export_timeout_millis=30000,
        )
        
        provider.add_span_processor(span_processor)
        logger.info("✅ OTLP exporter configured and added to TracerProvider")
    else:
        logger.warning("⚠️  No OTLP endpoint configured - spans will be generated but not exported")
    
    # Set as global tracer provider
    trace.set_tracer_provider(provider)
    logger.info("✅ TracerProvider set as global")
    
    # STEP 5: Configure Trace Propagation
    # =====================================
    # Use W3C Trace Context propagation
    # This extracts trace context from the 'traceparent' header
    # which is sent by Sentry's SentryPropagator alongside 'sentry-trace'
    logger.info("Configuring W3C Trace Context propagation")
    
    # TraceContextTextMapPropagator extracts from 'traceparent' header
    # Sentry's gateway sends BOTH 'sentry-trace' AND 'traceparent' headers
    set_global_textmap(TraceContextTextMapPropagator())
    logger.info("✅ Trace propagation configured (W3C Trace Context)")
    
    # STEP 6: Auto-instrument FastAPI and SQLite
    # ============================================
    # These instrumentors automatically create spans for:
    #   - HTTP requests/responses (FastAPIInstrumentor)
    #   - Database queries (SQLite3Instrumentor)
    logger.info("Setting up auto-instrumentation")
    
    # FastAPI instrumentation will be applied when the app is created
    # We'll call FastAPIInstrumentor().instrument_app(app) in app.py
    
    # SQLite instrumentation - applies globally
    SQLite3Instrumentor().instrument()
    
    logger.info("✅ Auto-instrumentation configured")
    
    logger.info("=" * 60)
    logger.info("🎉 Pure OpenTelemetry initialization complete!")
    logger.info("   Traces will be sent to Sentry via OTLP")
    logger.info("   NO sentry-sdk dependency used!")
    logger.info("=" * 60)


def get_tracer(name: str) -> trace.Tracer:
    """
    Get a tracer instance for creating custom spans.
    
    Usage in your code:
        tracer = get_tracer(__name__)
        with tracer.start_as_current_span("my_operation") as span:
            span.set_attribute("custom.attribute", "value")
            # Your code here
    
    Note: This uses pure OpenTelemetry API, not Sentry SDK!
    """
    return trace.get_tracer(name)


def add_span_attributes(span: trace.Span, **attributes) -> None:
    """
    Helper to add multiple attributes to a span at once.
    
    Usage:
        add_span_attributes(span,
            user_id="user123",
            product_count=5,
            query="laptop"
        )
    """
    for key, value in attributes.items():
        span.set_attribute(key, value)

