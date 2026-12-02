# Company Chat: everyday commands. `make help` lists them.
SHELL := /bin/sh
-include .env
export

OWUI := cd owui && uv run owui

.PHONY: help env models up seed pdfs down logs ps reset quality claude-on claude-off

help: ## list the commands
	@grep -hE '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-11s %s\n", $$1, $$2}'

env: ## create .env from .env.example with random secrets (never overwrites)
	@if [ -f .env ]; then echo ".env exists, left as is"; else \
	  sed -e "s/^WEBUI_SECRET_KEY=.*/WEBUI_SECRET_KEY=$$(openssl rand -hex 32)/" \
	      -e "s/^ADMIN_PASSWORD=.*/ADMIN_PASSWORD=$$(openssl rand -base64 18 | tr -d '/+=')/" \
	      -e "s/^BRIDGE_API_KEY=.*/BRIDGE_API_KEY=$$(openssl rand -hex 24)/" \
	      .env.example > .env && echo "wrote .env (admin password inside)"; fi

models: ## pull the local models the stack uses into the host's Ollama
	ollama pull $(EMBEDDING_MODEL)
	ollama pull $(TASK_MODEL)
	ollama pull $(GUARD_MODEL)
	ollama pull $(LOCAL_CHAT_MODEL)

up: ## start the stack and wait until healthy
	docker compose up -d --build --wait

seed: pdfs ## install the guard, index the knowledge PDFs, create the assistants (idempotent)
	$(OWUI) seed

pdfs: ## render knowledge/*/*.md into PDFs
	$(OWUI) pdfs

claude-on: ## enable the Claude backend module in .env
	sed -i 's/^COMPOSE_FILE=.*/COMPOSE_FILE=compose.yaml:compose.claude.yaml/' .env

claude-off: ## disable the Claude backend module in .env
	sed -i 's/^COMPOSE_FILE=.*/COMPOSE_FILE=compose.yaml/' .env

down: ## stop the stack (data kept)
	docker compose down

logs: ## follow the logs
	docker compose logs -f

ps: ## show the services
	docker compose ps

reset: ## stop and DELETE all Open WebUI data (users, chats, knowledge)
	@printf "Delete all Open WebUI data? [y/N] "; read a; [ "$$a" = y ] && docker compose down -v

quality: ## the quality gate of every component
	sh scripts/quality.sh
