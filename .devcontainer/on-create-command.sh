#!/bin/bash
# NO `set -e` HERE, DELIBERATELY.
#
# onCreateCommand exiting non-zero puts the whole codespace into RECOVERY MODE — a bare fallback
# container with none of the tooling — and GitHub reports it only as "a configuration error". Upstream's
# version ends with `pre-commit install --install-hooks`, and `pre-commit` is not in
# mcr.microsoft.com/devcontainers/python:3, so that line failed, `set -e` aborted, and EVERY codespace on
# this repository came up in recovery. Measured: an agent run sat for fourteen minutes against a
# recovery-mode container before it was killed.
#
# Nothing below is required for the repository to be usable — the test environment is provisioned
# separately — so a failure in any of it must not cost the whole container.

if ! command -v uv &> /dev/null; then
    echo "Installing uv..."
    curl -LsSf https://astral.sh/uv/install.sh | sh || echo "uv install failed — continuing"
    export PATH="$HOME/.cargo/bin:$HOME/.local/bin:$PATH"
fi

echo "Creating virtual environment and installing dependencies..."
uv sync || echo "uv sync failed — continuing without the uv venv"

# Optional convenience for a human editing in here. Never a reason to lose the container.
echo "Installing pre-commit hooks..."
if command -v pre-commit &> /dev/null; then
    pre-commit install --install-hooks || echo "pre-commit hooks failed — continuing"
else
    echo "pre-commit not installed in this image — skipping"
fi

echo "on-create finished"
exit 0
