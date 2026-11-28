set dotenv-load := true

# Install / refresh the workspace
sync:
    uv sync --all-packages

# Export the contract as JSON Schema into contracts/schema/
schema:
    uv run python -m warmgift_contracts.export

# Run all tests
test:
    uv run pytest

# Lint and format check
lint:
    uv run ruff check .
    uv run ruff format --check .

# Offline end-to-end run from a fixture profile
demo fixture="rowing":
    uv run warmgift run https://www.linkedin.com/in/example --fixture {{fixture}} --maker-dry-run
