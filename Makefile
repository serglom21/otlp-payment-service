.PHONY: help build up down logs clean test-health test-checkout test-error

help: ## Show this help message
	@echo "Sentry OTLP Demo - Available Commands:"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'

build: ## Build all Docker images
	docker-compose build

up: ## Start all services
	docker-compose up -d
	@echo ""
	@echo "✅ Services starting..."
	@echo "   Gateway:  http://localhost:5001"
	@echo "   Products: http://localhost:5002"
	@echo "   Payments: http://localhost:5003"
	@echo ""
	@echo "Wait a few seconds, then run: make test-health"

down: ## Stop all services
	docker-compose down

logs: ## View logs from all services
	docker-compose logs -f

logs-gateway: ## View Gateway service logs
	docker-compose logs -f gateway

logs-products: ## View Products service logs
	docker-compose logs -f products

logs-payments: ## View Payments service logs
	docker-compose logs -f payments

clean: ## Stop services and remove volumes
	docker-compose down -v
	@echo "✅ All services stopped and volumes removed"

restart: down up ## Restart all services

test-health: ## Test health endpoints of all services
	@echo "Testing Gateway..."
	@curl -s http://localhost:5001/health | jq || curl http://localhost:5001/health
	@echo ""
	@echo "Testing Products..."
	@curl -s http://localhost:5002/health | jq || curl http://localhost:5002/health
	@echo ""
	@echo "Testing Payments..."
	@curl -s http://localhost:5003/health | jq || curl http://localhost:5003/health

test-products: ## List all products (creates distributed trace)
	@echo "Fetching products through Gateway..."
	@curl -s http://localhost:5001/api/products | jq || curl http://localhost:5001/api/products

test-search: ## Search products (creates distributed trace)
	@echo "Searching for 'laptop'..."
	@curl -s "http://localhost:5001/api/products/search?q=laptop" | jq || curl "http://localhost:5001/api/products/search?q=laptop"

test-checkout: ## Simulate a complete checkout (full distributed trace!)
	@echo "Simulating checkout (creates distributed trace across all 3 services)..."
	@curl -s -X POST http://localhost:5001/api/checkout \
		-H "Content-Type: application/json" \
		-d '{"user_id":"user123","items":[{"product_id":"prod_1","quantity":2}],"payment_method":"credit_card"}' \
		| jq || curl -X POST http://localhost:5001/api/checkout \
		-H "Content-Type: application/json" \
		-d '{"user_id":"user123","items":[{"product_id":"prod_1","quantity":2}],"payment_method":"credit_card"}'

test-error: ## Trigger an error (demonstrates error tracking)
	@echo "Triggering intentional error..."
	@curl -s http://localhost:5001/api/error || true

test-slow: ## Test slow endpoint (performance monitoring)
	@echo "Testing slow endpoint (3 seconds)..."
	@curl -s "http://localhost:5001/api/slow?delay=3" | jq || curl "http://localhost:5001/api/slow?delay=3"

demo: ## Run a full demo scenario
	@echo "🎬 Running full demo scenario..."
	@echo ""
	@echo "1️⃣ Health checks..."
	@make test-health
	@sleep 2
	@echo ""
	@echo "2️⃣ Listing products..."
	@make test-products
	@sleep 2
	@echo ""
	@echo "3️⃣ Searching products..."
	@make test-search
	@sleep 2
	@echo ""
	@echo "4️⃣ Complete checkout (distributed trace)..."
	@make test-checkout
	@sleep 2
	@echo ""
	@echo "5️⃣ Triggering error..."
	@make test-error
	@sleep 2
	@echo ""
	@echo "✅ Demo complete! Check your Sentry dashboard for traces and errors."

status: ## Check status of all services
	docker-compose ps
