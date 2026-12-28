#!/bin/bash

set -e

# Check if an argument is provided
if [ $# -eq 0 ]; then
    echo "Please provide a path argument."
    echo "Usage: $0 <path>"
    exit 1
fi

# store project argument
project_arg="$1"

case "$project_arg" in
    fastapi|flask|nextjs-fastapi|nextjs-flask) ;;
    *)
        echo "Invalid project argument."
        exit 1
        ;;
esac

if [ -z "$QSTASH_TOKEN" ]; then
    echo "Please set the QSTASH_TOKEN environment variable."
    exit 1
fi

# install the SDK from this repository
cd "$(dirname "$0")/.."
pip install -e .

# install dependencies
cd "examples/$project_arg"
pip install -r requirements.txt
if [ -f package.json ]; then
    npm install
fi

# Start ngrok, and stop it when the script exits
ngrok http localhost:8000 --log=stdout > ngrok.log &
NGROK_PID=$!
trap 'kill "$NGROK_PID" 2>/dev/null' EXIT
sleep 5  # Allow some time for ngrok to start

# Extract the ngrok URL from the logs
ngrok_url=$(grep -o ' url=https://[^ ]*' ngrok.log | cut -d '=' -f 2 | head -n1)
if [ -z "$ngrok_url" ]; then
    echo "Could not start the ngrok tunnel. See the log:"
    cat ngrok.log
    exit 1
fi
export UPSTASH_WORKFLOW_URL="$ngrok_url"

echo "Setup complete. Full URL: $ngrok_url"
echo "Press Ctrl+C to stop the server and ngrok."

# Start the server
if [ "$project_arg" == "fastapi" ]; then
    uvicorn main:app --reload
elif [ "$project_arg" == "flask" ]; then
    flask --app main run -p 8000
elif [ "$project_arg" == "nextjs-fastapi" ]; then
    npm run dev
elif [ "$project_arg" == "nextjs-flask" ]; then
    npm run dev
fi
