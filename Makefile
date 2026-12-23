.DEFAULT_GOAL := help
EXPLORE := docker compose -f compose.yml -f compose.explore.yml
LGTM    := docker compose -f compose.yml -f compose.lgtm.yml

help: ## Show this help
	@grep -E '^[a-z-]+: .*##' $(MAKEFILE_LIST) | sed -E 's/:.*## /\t/' | expand -t 14

env: ## Create .env with generated secrets
	@scripts/init-env.sh

models: env ## Pull the models into native Ollama
	@set -a; . ./.env; set +a; for m in $$CHAT_MODEL $$CHAT_SMALL_MODEL $$EMBED_MODEL; do ollama pull $$m; done

explore: env ## Step 1: start with the all-in-one image
	$(EXPLORE) up -d --build --remove-orphans --wait

up: env ## Step 2: start with separate components
	$(LGTM) up -d --build --remove-orphans --wait

down: ## Stop everything, keep the data
	$(LGTM) down --remove-orphans

destroy: ## Stop everything and DELETE all stored data
	$(LGTM) down --remove-orphans --volumes

ingest: ## Rebuild the vector collection from corpus/
	@curl -fsS -X POST http://localhost:8000/ingest; echo

ask: ## Ask a question: make ask Q="..."
	@python3 -c 'import json,sys; print(json.dumps({"question": sys.argv[1]}))' "$(Q)" \
	  | curl -fsS http://localhost:8000/ask -H 'Content-Type: application/json' -d @-; echo

smoke: ## Step 2: prove that logs, metrics and traces all arrive
	@python3 scripts/smoke.py

ps: ## Container status
	@$(LGTM) ps

password: ## Print the Grafana password (user: admin)
	@grep '^GRAFANA_ADMIN_PASSWORD=' .env | cut -d= -f2-

.PHONY: help env models explore up down destroy ingest ask smoke ps password
