# syntax=docker/dockerfile:1

FROM python:3.12-slim-bookworm AS deploy

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PIP_ROOT_USER_ACTION=ignore

RUN --mount=type=cache,target=/root/.cache/pip,sharing=locked \
  pip install -U pip

WORKDIR /app

# Install dependencies
RUN --mount=type=cache,target=/root/.cache/pip,sharing=locked \
  --mount=type=bind,source=.,target=/tmp/package,rw \
  pip install /tmp/package

# Copy source code (if not installed as package, but here we install it)
# If we want to run the script directly from src/bot.py, we might need to copy it if it's not included in the package build.
# The template seems to install the package.

# Create directory for data
RUN mkdir -p reflections lancedb_data

CMD ["python", "src/bot.py"]
