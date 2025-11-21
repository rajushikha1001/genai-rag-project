#!/usr/bin/env bash
# deploy.sh - simple helper to deploy docker image on remote VM by ssh
# usage: ./deploy.sh <ssh_user>@<host> <image_name:tag>

set -euo pipefail

REMOTE=$1
IMAGE=$2

echo "Deploying $IMAGE to $REMOTE"
ssh "$REMOTE" <<EOF
  docker pull $IMAGE
  docker stop genai_rag_app || true
  docker rm genai_rag_app || true
  docker run -d --name genai_rag_app -v /opt/genai/model:/data/model -p 8000:8000 $IMAGE
EOF

echo "Deployed."
