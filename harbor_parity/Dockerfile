FROM python:3.12-slim-bookworm
ARG CODEX_VERSION
RUN apt-get update && apt-get install -y --no-install-recommends bash curl \
    && apt-get install -y nodejs npm ripgrep \
    && rm -rf /var/lib/apt/lists/*
SHELL ["/bin/bash", "-c"]
RUN test -n "$CODEX_VERSION" \
    && curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.2/install.sh | bash \
    && export NVM_DIR="$HOME/.nvm" && . "$NVM_DIR/nvm.sh" \
    && nvm install 22 && nvm alias default 22 \
    && npm install -g "@openai/codex@$CODEX_VERSION" \
    && ln -sf "$(which node)" /usr/local/bin/node \
    && ln -sf "$(which codex)" /usr/local/bin/codex
WORKDIR /app
