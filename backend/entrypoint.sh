#!/bin/bash
set -e

# Auto-detect optimal worker count if not explicitly set
if [ -z "$WORKERS" ]; then
    # Use 2/3 of available cores for workers
    # This leaves headroom for OS, DB, Redis, and other services
    WORKERS=$(python -c "
import multiprocessing
cores = multiprocessing.cpu_count()
# Use 2/3 of cores, minimum 2, maximum 16
workers = max(2, min(int(cores * 2 / 3), 16))
print(workers)
")
    CPU_COUNT=$(python -c "import multiprocessing; print(multiprocessing.cpu_count())")
    echo "Auto-detected $CPU_COUNT CPU cores → using $WORKERS workers (2/3 of available)"
else
    echo "Using configured $WORKERS workers"
fi

# Set defaults for optional env vars
BIND_HOST="${BIND_HOST:-0.0.0.0}"
BIND_PORT="${BIND_PORT:-8000}"
LOG_LEVEL="${LOG_LEVEL:-info}"

echo "============================================"
echo "  CALCULATION ENGINE STARTING"
echo "  Workers:    $WORKERS"
echo "  Bind:       $BIND_HOST:$BIND_PORT"
echo "  Log Level:  $LOG_LEVEL"
echo "============================================"

# Check if we're in development mode
if [ "$DEBUG" = "true" ] || [ "$DEBUG" = "True" ] || [ "$DEBUG" = "1" ]; then
    echo "⚠️  DEBUG mode: Using single uvicorn worker with --reload"
    echo "   For performance testing, set DEBUG=false"
    exec uvicorn src.main:app \
        --host "$BIND_HOST" \
        --port "$BIND_PORT" \
        --reload \
        --log-level "$LOG_LEVEL"
else
    # Production mode: gunicorn with multiple uvicorn workers
    # Each worker is a separate Python process with its own GIL
    # This enables true parallel CPU utilization for Swiss Ephemeris calculations
    exec gunicorn src.main:app \
        --workers "$WORKERS" \
        --worker-class uvicorn.workers.UvicornWorker \
        --bind "$BIND_HOST:$BIND_PORT" \
        --log-level "$LOG_LEVEL" \
        --timeout 120 \
        --graceful-timeout 30 \
        --keep-alive 5 \
        --max-requests 1000 \
        --max-requests-jitter 50 \
        --preload \
        --access-logfile - \
        --error-logfile -
fi
