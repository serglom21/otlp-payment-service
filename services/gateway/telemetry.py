"""
Gateway Service Telemetry Configuration
========================================

This service uses SENTRY SDK + OPENTELEMETRY (Hybrid Approach)

Key concept: We use Sentry SDK but tell it to use OpenTelemetry for instrumentation.
This gives us:
  - Full Sentry features (errors, breadcrumbs, releases, user context)
  - OpenTelemetry-compatible tracing (can communicate with pure OTel services)
  - Best of both worlds!

Configuration Steps:
1. Initialize Sentry SDK with instrumenter="otel"
2. Set up OpenTelemetry TracerProvider
3. Add SentrySpanProcessor (this sends spans to Sentry)
4. Configure SentryPropagator (propagates trace context to downstream services)
5. Set up auto-instrumentation for Flask and Requests
"""

import os
import logging
from typing import Optional

import sentry_sdk
from opentelemetry import trace
from opentelemetry.propagate import set_global_textmap
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.resources import Resource, SERVICE_NAME, SERVICE_VERSION
from opentelemetry.instrumentation.flask import FlaskInstrumentor
from opentelemetry.instrumentation.requests import RequestsInstrumentor
from opentelemetry.trace.propagation.tracecontext import TraceContextTextMapPropagator
from opentelemetry.propagators.composite import CompositePropagator
from sentry_sdk.integrations.opentelemetry import (
    SentrySpanProcessor,
    SentryPropagator,
)

logger = logging.getLogger(__name__)


def init_telemetry(service_name: str = "gateway-service", flask_app=None) -> None:
    """
    Initialize Sentry SDK with OpenTelemetry instrumentation.
    
    This is the HYBRID APPROACH:
    - Uses sentry-sdk for initialization
    - Sets instrumenter="otel" to use OpenTelemetry instead of native Sentry spans
    - Adds SentrySpanProcessor to send OTel spans to Sentry
    """
    
    sentry_dsn = os.getenv("GATEWAY_DSN")
    if not sentry_dsn:
        logger.warning("GATEWAY_DSN not set. Telemetry will not be sent to Sentry.")
        return
    
    environment = os.getenv("SENTRY_ENVIRONMENT", "development")
    release = os.getenv("SENTRY_RELEASE", "unknown")
    traces_sample_rate = float(os.getenv("TRACES_SAMPLE_RATE", "1.0"))
    debug = os.getenv("DEBUG", "false").lower() == "true"
    
    # STEP 1: Initialize Sentry SDK with OpenTelemetry instrumentation
    # ================================================================
    # Key parameter: instrumenter="otel"
    # This tells Sentry to use OpenTelemetry for creating spans instead of
    # its native instrumentation
    logger.info(f"Initializing Sentry SDK for {service_name}")
    logger.info(f"  - DSN: {sentry_dsn[:50]}...")
    logger.info(f"  - Environment: {environment}")
    logger.info(f"  - Release: {release}")
    logger.info(f"  - Sample Rate: {traces_sample_rate}")
    
    sentry_sdk.init(
        dsn=sentry_dsn,
        # Enable OpenTelemetry instrumentation instead of native Sentry
        instrumenter="otel",
        
        # Tracing configuration
        traces_sample_rate=traces_sample_rate,
        
        # Include request data and user IP
        send_default_pii=True,
        
        # Environment and release tracking
        environment=environment,
        release=release,
        
        # Debug mode (useful for development)
        debug=debug,
        
        # Attach stack traces to messages
        attach_stacktrace=True,
    )
    
    logger.info("✅ Sentry SDK initialized with instrumenter='otel'")
    
    # STEP 2: Create OpenTelemetry TracerProvider with Resource attributes
    # =====================================================================
    # Resource attributes help identify the service in Sentry
    resource = Resource.create({
        SERVICE_NAME: service_name,
        SERVICE_VERSION: release,
        "deployment.environment": environment,
    })
    
    provider = TracerProvider(resource=resource)
    
    # STEP 3: Add SentrySpanProcessor
    # =================================
    # This is the MAGIC! SentrySpanProcessor receives all OpenTelemetry spans
    # and forwards them to Sentry. This is how OTel spans show up in Sentry.
    logger.info("Adding SentrySpanProcessor to TracerProvider")
    provider.add_span_processor(SentrySpanProcessor())
    
    # Set as global tracer provider
    trace.set_tracer_provider(provider)
    logger.info("✅ OpenTelemetry TracerProvider configured")
    
    # STEP 4: Set up trace propagation with Composite Propagator
    # ===========================================================
    # Use BOTH SentryPropagator and W3C TraceContext for maximum compatibility:
    # - SentryPropagator: Sends sentry-trace header (for Sentry-instrumented services)
    # - TraceContextTextMapPropagator: Sends traceparent header (for pure OTel services)
    # 
    # This allows us to communicate with:
    # - Native Sentry services (Payments) via sentry-trace
    # - Pure OTel services (Products) via traceparent
    # - Frontend via sentry-trace
    logger.info("Configuring Composite Propagator (Sentry + W3C Trace Context)")
    
    composite_propagator = CompositePropagator([
        SentryPropagator(),              # Sentry-specific propagation
        TraceContextTextMapPropagator(), # W3C standard propagation
    ])
    set_global_textmap(composite_propagator)
    logger.info("✅ Trace propagation configured (Sentry + W3C)")
    
    # STEP 5: Auto-instrument Flask and Requests
    # ============================================
    # These instrumentors automatically create spans for:
    # - Incoming HTTP requests (FlaskInstrumentor)
    # - Outgoing HTTP requests (RequestsInstrumentor)
    logger.info("Setting up auto-instrumentation")
    if flask_app:
        # Instrument the specific Flask app to ensure trace context extraction
        FlaskInstrumentor().instrument_app(flask_app)
        logger.info(f"✅ Flask app instrumented: {flask_app}")
    else:
        FlaskInstrumentor().instrument()
        logger.info("✅ Flask instrumentation enabled (auto-discovery)")
    
    RequestsInstrumentor().instrument()
    logger.info("✅ Auto-instrumentation enabled for Flask and Requests")
    
    logger.info("=" * 60)
    logger.info("🎉 Gateway telemetry initialization complete!")
    logger.info("=" * 60)


def get_tracer(name: str) -> trace.Tracer:
    """
    Get a tracer instance for creating custom spans.
    
    Usage in your code:
        tracer = get_tracer(__name__)
        with tracer.start_as_current_span("my_operation") as span:
            span.set_attribute("custom.attribute", "value")
            # Your code here
    """
    return trace.get_tracer(name)


