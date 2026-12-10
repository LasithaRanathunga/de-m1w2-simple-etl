#!/usr/bin/env bash

set -euo pipefail

# ------------------------------------------------------------
# Configuration
# ------------------------------------------------------------

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TERRAFORM_DIR="$PROJECT_ROOT/terraform"
ETL_SCRIPT="/home/jovyan/jobs/transform_mysql_tables_into_analytics_data.py"

# Prevent Git Bash on Windows from converting Docker paths.
export MSYS_NO_PATHCONV=1

# ------------------------------------------------------------
# Helper functions
# ------------------------------------------------------------

log() {
    echo ""
    echo "============================================================"
    echo "$1"
    echo "============================================================"
}

fail() {
    echo ""
    echo "ERROR: $1"
    echo ""
    exit 1
}

# ------------------------------------------------------------
# Check required commands
# ------------------------------------------------------------

log "Checking required commands"

command -v docker >/dev/null 2>&1 || fail "Docker is not installed or not available in PATH."
command -v terraform >/dev/null 2>&1 || fail "Terraform is not installed or not available in PATH."

echo "Docker: $(docker --version)"
echo "Terraform: $(terraform version | head -n 1)"

# ------------------------------------------------------------
# Start Docker services
# ------------------------------------------------------------

log "Starting Docker services"

cd "$PROJECT_ROOT"

docker compose up -d

# ------------------------------------------------------------
# Show service status
# ------------------------------------------------------------

log "Docker service status"

docker compose ps

# ------------------------------------------------------------
# Terraform
# ------------------------------------------------------------

log "Provisioning infrastructure with Terraform"

cd "$TERRAFORM_DIR"

terraform init -input=false
terraform apply -auto-approve -input=false

# ------------------------------------------------------------
# Run PySpark ETL
# ------------------------------------------------------------

log "Running PySpark ETL"

cd "$PROJECT_ROOT"

docker compose exec -T jupyter python "$ETL_SCRIPT"

# ------------------------------------------------------------
# Find JupyterLab URL
# ------------------------------------------------------------

log "Finding JupyterLab URL"

JUPYTER_URL=""

for i in {1..10}; do
    JUPYTER_URL="$(docker compose logs jupyter 2>&1 | grep -oE 'http://127\.0\.0\.1:8888/lab\?token=[a-zA-Z0-9]+' | tail -n 1 || true)"

    if [ -n "$JUPYTER_URL" ]; then
        break
    fi

    sleep 1
done

if [ -z "$JUPYTER_URL" ]; then
    fail "Could not find the JupyterLab URL in the Jupyter container logs."
fi

# Replace 127.0.0.1 with localhost for a cleaner user-facing URL.
JUPYTER_URL="${JUPYTER_URL/127.0.0.1/localhost}"

# ------------------------------------------------------------
# Final status
# ------------------------------------------------------------

log "Pipeline completed successfully"

docker compose ps

echo ""
echo "============================================================"
echo "                 NEXT STEP"
echo "============================================================"
echo ""
echo "Open the JupyterLab link below:"
echo ""
echo "  >>> $JUPYTER_URL <<<"
echo ""
echo "Then go to:"
echo ""
echo "  Work → Analytics_Dashboard.ipynb"
echo ""
echo "Run the notebook cells to open the analytics dashboard."
echo ""
echo "============================================================"