"""
Telemetry Configuration - Payments Service
===========================================

Native Sentry SDK configuration (no OpenTelemetry).
This is the traditional, straightforward approach.
"""

import os
import logging
from typing import Optional

import sentry_sdk
from sentry_sdk.integrations.flask import FlaskIntegration
from sentry_sdk.integrations.logging import LoggingIntegration

logger = logging.getLogger(__name__)


def init_telemetry(service_name: str = "payments-service") -> None:
    """
    Initialize Sentry SDK with native instrumentation.
    
    Features:
    - Automatic Flask instrumentation
    - Error capture
    - Performance monitoring
    - Breadcrumbs
    - User context
    
    No OpenTelemetry complexity!
    """
    sentry_dsn = os.getenv("PAYMENTS_DSN")
    if not sentry_dsn:
        logger.warning("PAYMENTS_DSN not configured - Sentry will not be initialized")
        return

    environment = os.getenv("SENTRY_ENVIRONMENT", "development")
    release = os.getenv("SENTRY_RELEASE", "payments-service@1.0.0")
    traces_sample_rate = float(os.getenv("TRACES_SAMPLE_RATE", "1.0"))
    debug = os.getenv("DEBUG", "false").lower() == "true"

    logger.info(f"Initializing Sentry for {service_name}")
    logger.info(f"  - Environment: {environment}")
    logger.info(f"  - Release: {release}")
    logger.info(f"  - Traces Sample Rate: {traces_sample_rate}")

    sentry_sdk.init(
        dsn=sentry_dsn,
        environment=environment,
        release=release,
        
        # Performance monitoring
        traces_sample_rate=traces_sample_rate,
        
        # Integrations
        integrations=[
            FlaskIntegration(),
            LoggingIntegration(
                level=logging.INFO,
                event_level=logging.ERROR
            ),
        ],
        
        # Send default PII (for demo purposes)
        send_default_pii=True,
        
        # Debug mode
        debug=debug,
    )

    logger.info("✅ Sentry initialized successfully (Native SDK)")


def set_user_context(user_id: str, email: Optional[str] = None) -> None:
    """Set user context for Sentry."""
    user_data = {"id": user_id}
    if email:
        user_data["email"] = email
    sentry_sdk.set_user(user_data)


def add_breadcrumb(category: str, message: str, level: str = "info", **data) -> None:
    """Add a breadcrumb for debugging."""
    sentry_sdk.add_breadcrumb(
        category=category,
        message=message,
        level=level,
        data=data
    )


def capture_message(message: str, level: str = "info") -> None:
    """Capture a message in Sentry."""
    sentry_sdk.capture_message(message, level=level)

