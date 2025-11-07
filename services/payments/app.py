"""
Payments Service
================

This service uses NATIVE SENTRY SDK (Traditional Approach)

Demonstrates:
- Traditional Sentry SDK with Flask
- Native Sentry span API
- Automatic breadcrumbs
- User context tracking
- Rich error capture
- Simple configuration

No OpenTelemetry complexity!
"""

import os
import logging
import time
import random
from typing import Dict, Any

from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
import sentry_sdk

# Import our telemetry configuration
from telemetry import (
    init_telemetry,
    set_user_context,
    add_breadcrumb,
    capture_message
)

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize telemetry BEFORE creating the app
init_telemetry("payments-service")

# Create Flask app
# Flask integration is automatic with native Sentry SDK!
app = Flask(__name__)

# Enable CORS for frontend/gateway access
CORS(app, resources={
    r"/*": {
        "origins": "*",  # Allow all origins for this demo
        "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization", "sentry-trace", "baggage"],
    }
})


# =============================================================================
# Health Check Endpoint
# =============================================================================

@app.route("/health", methods=["GET"])
def health_check():
    """Health check endpoint."""
    return jsonify({
        "status": "healthy",
        "service": "payments",
        "version": os.getenv("SENTRY_RELEASE", "1.0.0"),
        "instrumentation": "native-sentry-sdk"
    }), 200


# =============================================================================
# Payment Processing Endpoints
# =============================================================================

@app.route("/api/payments/process", methods=["POST"])
def process_payment():
    """
    Process a payment transaction.
    
    Demonstrates:
    - Native Sentry span creation
    - User context
    - Breadcrumbs
    - Error capture with rich context
    """
    
    data = request.get_json()
    
    # Extract payment details
    amount = data.get("amount", 0)
    method = data.get("method", "unknown")
    user_id = data.get("user_id")
    
    # Start a transaction (native Sentry way)
    # Note: Flask integration automatically creates a transaction for each request
    # But we can create custom spans within it
    with sentry_sdk.start_span(
        op="payment.process",
        description="Process payment transaction"
    ) as span:
        
        # Add tags to the span (Sentry-specific API)
        span.set_tag("payment.method", method)
        span.set_tag("payment.amount", amount)
        
        # Set additional context (key-value pairs)
        span.set_data("payment.details", {
            "amount": amount,
            "method": method,
            "currency": "USD"
        })
        
        # Set user context (this is a Sentry SDK feature!)
        if user_id:
            set_user_context(user_id=user_id)
            span.set_tag("user.id", user_id)
        
        # Add breadcrumb (activity log)
        add_breadcrumb(
            f"Processing payment of ${amount}",
            category="payment",
            level="info",
            data={"amount": amount, "method": method}
        )
        
        logger.info(f"Processing payment: ${amount} via {method}")
        
        try:
            # STEP 1: Validate payment details
            with sentry_sdk.start_span(
                op="payment.validate",
                description="Validate payment details"
            ) as validate_span:
                validate_span.set_data("amount", amount)
                validate_span.set_data("method", method)
                
                if amount <= 0:
                    raise ValueError("Amount must be greater than 0")
                
                if method not in ["credit_card", "debit_card", "paypal", "bank_transfer"]:
                    raise ValueError(f"Invalid payment method: {method}")
                
                add_breadcrumb("Payment details validated", category="payment")
                time.sleep(0.1)  # Simulate validation
            
            # STEP 2: Check fraud detection
            with sentry_sdk.start_span(
                op="payment.fraud_check",
                description="Run fraud detection"
            ) as fraud_span:
                fraud_span.set_data("amount", amount)
                
                # Simulate fraud check
                time.sleep(0.2)
                
                # 10% chance of flagging as suspicious for demo
                if random.random() < 0.1 and amount > 500:
                    fraud_span.set_tag("fraud.flagged", True)
                    add_breadcrumb(
                        "Transaction flagged by fraud detection",
                        category="payment",
                        level="warning",
                        data={"amount": amount, "reason": "high_amount"}
                    )
                    
                    # Capture a message (not an error, but something to note)
                    capture_message(
                        f"High-value transaction flagged: ${amount}",
                        level="warning",
                        tags={"amount": str(amount), "user_id": user_id}
                    )
                else:
                    fraud_span.set_tag("fraud.flagged", False)
                
                add_breadcrumb("Fraud check completed", category="payment")
            
            # STEP 3: Process with payment gateway
            with sentry_sdk.start_span(
                op="payment.gateway",
                description=f"Process via {method}"
            ) as gateway_span:
                gateway_span.set_data("method", method)
                gateway_span.set_data("amount", amount)
                
                # Simulate payment gateway processing
                time.sleep(0.5)
                
                # 5% chance of payment failure for demo
                if random.random() < 0.05:
                    gateway_span.set_tag("payment.status", "failed")
                    add_breadcrumb(
                        "Payment gateway declined",
                        category="payment",
                        level="error",
                        data={"reason": "insufficient_funds"}
                    )
                    raise Exception("Payment gateway declined: Insufficient funds")
                
                gateway_span.set_tag("payment.status", "success")
                add_breadcrumb("Payment processed successfully", category="payment")
            
            # Generate transaction ID
            transaction_id = f"txn_{int(time.time())}_{random.randint(1000, 9999)}"
            
            # Set transaction data on the span
            span.set_data("transaction_id", transaction_id)
            span.set_tag("payment.status", "success")
            
            logger.info(f"Payment successful: {transaction_id}")
            
            return jsonify({
                "status": "success",
                "transaction_id": transaction_id,
                "amount": amount,
                "method": method,
                "message": "Payment processed successfully"
            }), 200
            
        except ValueError as e:
            # Validation error
            logger.error(f"Payment validation failed: {e}")
            span.set_tag("payment.status", "validation_failed")
            
            # Capture exception (Sentry will automatically link it to this transaction)
            sentry_sdk.capture_exception(e)
            
            return jsonify({
                "status": "error",
                "error": "Validation failed",
                "message": str(e)
            }), 400
            
        except Exception as e:
            # Payment processing error
            logger.error(f"Payment processing failed: {e}")
            span.set_tag("payment.status", "failed")
            span.set_tag("error", True)
            
            # Capture exception with full context
            # Sentry SDK automatically includes:
            # - Stack trace
            # - All breadcrumbs
            # - User context
            # - Request data
            # - Current transaction
            sentry_sdk.capture_exception(e)
            
            return jsonify({
                "status": "error",
                "error": "Payment processing failed",
                "message": str(e)
            }), 500


@app.route("/api/payments/refund", methods=["POST"])
def process_refund():
    """
    Process a refund.
    Demonstrates similar patterns for a different operation.
    """
    
    data = request.get_json()
    transaction_id = data.get("transaction_id")
    amount = data.get("amount", 0)
    
    with sentry_sdk.start_span(op="payment.refund", description="Process refund") as span:
        span.set_data("transaction_id", transaction_id)
        span.set_data("refund_amount", amount)
        
        add_breadcrumb(
            f"Processing refund for transaction {transaction_id}",
            category="payment",
            data={"amount": amount, "transaction_id": transaction_id}
        )
        
        logger.info(f"Processing refund: ${amount} for {transaction_id}")
        
        try:
            # Simulate refund processing
            time.sleep(0.3)
            
            # 3% chance of refund failure
            if random.random() < 0.03:
                raise Exception("Refund failed: Transaction not found or already refunded")
            
            refund_id = f"refund_{int(time.time())}_{random.randint(1000, 9999)}"
            
            span.set_data("refund_id", refund_id)
            span.set_tag("refund.status", "success")
            
            add_breadcrumb("Refund processed successfully", category="payment")
            
            return jsonify({
                "status": "success",
                "refund_id": refund_id,
                "amount": amount,
                "transaction_id": transaction_id,
                "message": "Refund processed successfully"
            }), 200
            
        except Exception as e:
            logger.error(f"Refund failed: {e}")
            span.set_tag("refund.status", "failed")
            sentry_sdk.capture_exception(e)
            
            return jsonify({
                "status": "error",
                "error": "Refund failed",
                "message": str(e)
            }), 500


@app.route("/api/payments/status/<transaction_id>", methods=["GET"])
def get_payment_status(transaction_id: str):
    """
    Get payment status (simulated).
    """
    
    with sentry_sdk.start_span(
        op="payment.status_check",
        description=f"Check status for {transaction_id}"
    ) as span:
        span.set_data("transaction_id", transaction_id)
        
        logger.info(f"Checking status for transaction: {transaction_id}")
        
        # Simulate status check
        time.sleep(0.1)
        
        # Simulate status
        statuses = ["completed", "pending", "failed"]
        status = random.choice(statuses)
        
        span.set_tag("payment.status", status)
        
        return jsonify({
            "transaction_id": transaction_id,
            "status": status,
            "amount": random.uniform(10, 1000)
        }), 200


# =============================================================================
# Error Demonstration Endpoints
# =============================================================================

@app.route("/api/error", methods=["GET"])
def trigger_error():
    """
    Deliberately trigger an error to demonstrate Sentry's error tracking.
    
    With native Sentry SDK, you get:
    - Full stack trace
    - All breadcrumbs leading up to the error
    - User context (if set)
    - Request data
    - Environment information
    """
    
    add_breadcrumb("About to trigger intentional error", category="demo")
    
    # This will be captured with full context
    raise Exception("Intentional error from payments service - demonstrating rich error tracking!")


@app.route("/api/slow", methods=["GET"])
def slow_payment():
    """
    Simulate a slow payment operation.
    """
    
    delay = float(request.args.get("delay", "3.0"))
    
    with sentry_sdk.start_span(op="payment.slow", description="Slow payment") as span:
        span.set_data("delay_seconds", delay)
        
        add_breadcrumb(f"Simulating slow payment ({delay}s)", category="performance")
        
        logger.info(f"Simulating slow payment operation ({delay}s)")
        time.sleep(delay)
        
        return jsonify({
            "message": f"Payment completed after {delay} seconds",
            "delay": delay
        }), 200


# =============================================================================
# Application Entry Point
# =============================================================================

if __name__ == "__main__":
    port = int(os.getenv("PORT", "5003"))
    debug = os.getenv("DEBUG", "false").lower() == "true"
    
    logger.info("=" * 60)
    logger.info("🚀 Starting Payments Service")
    logger.info(f"   Port: {port}")
    logger.info(f"   Debug: {debug}")
    logger.info(f"   Instrumentation: Native Sentry SDK")
    logger.info("=" * 60)
    
    app.run(host="0.0.0.0", port=port, debug=debug)




