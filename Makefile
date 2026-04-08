# =============================================================================
# Makefile — Shortcuts for common Docker operations
# =============================================================================
# Instead of typing long docker compose commands, just run:
#   make stack       — start everything
#   make down        — stop everything
#   make logs        — watch live logs from all services
#
# .PHONY tells Make these aren't real files — they're just command names.
# Without it, if a file named "stack" existed, Make would skip the command.
# =============================================================================

.PHONY: stack build-stack rebuild-stack down logs

# Start all services in the background (-d = detached mode)
stack:
	docker compose up -d

# Build images from Dockerfiles, then start. Use after changing dependencies
# (requirements.txt, package.json) since those are baked into the image.
build-stack:
	docker compose up -d --build

# Full clean rebuild — no cached layers. Use when something is truly broken
# or you want to ensure a completely fresh environment.
rebuild-stack:
	docker compose build --no-cache
	docker compose up -d --force-recreate

# Stop and remove all containers (but keep volumes/data)
# To also wipe the database: docker compose down -v
down:
	docker compose down

# Stream live logs from all services. Ctrl+C to stop watching (containers keep running).
logs:
	docker compose logs -f
