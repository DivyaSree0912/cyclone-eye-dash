# Docker
#
# Container definitions for the MoES Cyclone AI Predictor.
#
# ## Files (to be created)
#
# - `Dockerfile.backend` — FastAPI + PyTorch model serving
# - `Dockerfile.frontend` — Node.js build + static serving
# - `docker-compose.yml` — Full-stack local development orchestration
#
# ## Usage (future)
#
# ```bash
# # Build and run the full stack
# docker compose up --build
#
# # Build backend only
# docker build -f docker/Dockerfile.backend -t cyclone-backend .
# ```
