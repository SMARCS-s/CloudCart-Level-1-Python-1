#!/usr/bin/env bash
# Run once on a new EC2 instance (Amazon Linux 2023) to install Docker.
# After it finishes, log out and back in so the docker group applies.
set -euo pipefail
sudo dnf install -y docker
sudo systemctl enable --now docker
sudo usermod -aG docker "$USER"
echo "Docker installed. Log out and back in, then run: docker run hello-world"
