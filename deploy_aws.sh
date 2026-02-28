#!/usr/bin/env bash
# Simple script to build and run Docker image locally for AWS/EC2 usage.
set -euo pipefail

IMAGE_NAME="ai-smart-interview-coach:latest"

echo "Building Docker image..."
docker build -t ${IMAGE_NAME} .

echo "To run locally:"
echo "  docker run --rm -p 8501:8501 -e OPENAI_API_KEY=your_key ${IMAGE_NAME}"

echo "For EC2 deployment: push this image to your registry and create an ECS task or run on the instance."
#!/usr/bin/env bash
set -euo pipefail

APP_NAME="ai-coach"
IMAGE_NAME="ai-coach:latest"
HOST_PORT=80
CONTAINER_PORT=8501

sudo apt-get update -y
sudo apt-get install -y docker.io

sudo systemctl enable docker
sudo systemctl start docker

sudo docker build -t "${IMAGE_NAME}" .

if sudo docker ps -a --format '{{.Names}}' | grep -Eq "^${APP_NAME}\$"; then
  sudo docker rm -f "${APP_NAME}"
fi

sudo docker run -d \
  --name "${APP_NAME}" \
  --restart unless-stopped \
  -p "${HOST_PORT}:${CONTAINER_PORT}" \
  --env-file .env \
  "${IMAGE_NAME}"

echo "Application is running on port ${HOST_PORT}."

