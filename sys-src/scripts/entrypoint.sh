#!/bin/bash

# -----------------------------------------------------------------------------
# Adapted from: https://www.sitepoint.com/ollama-local-llm-production-deployment-docker/
# Description: Custom entrypoint for starting the Ollama server 
#              and pulling the specified model before accepting traffic.
# -----------------------------------------------------------------------------

set -e

# Start Ollama server in the background
ollama serve &
SERVER_PID=$!

# Wait for server to be ready
#TODO verbessern durch max. versuche das nicht unendlich probiert wird
echo "Waiting for Ollama server to start..."
until ollama list > /dev/null; do
  sleep 10
done

# Pull the specified model (defaults to qwen2.5:7b)
MODEL_NAME="${MODEL_NAME:-qwen2.5:7b}"
echo "Pulling model: $MODEL_NAME"
ollama pull "$MODEL_NAME"

echo "Model $MODEL_NAME ready. Server accepting traffic."

# Bring server back to foreground
wait $SERVER_PID
