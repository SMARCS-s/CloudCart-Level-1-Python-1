# A Jenkins image that has what the CloudCart Jenkinsfile needs: Docker CLI, Python, Maven and JDK 17.
FROM jenkins/jenkins:lts-jdk17
USER root
RUN apt-get update \
 && apt-get install -y --no-install-recommends docker.io python3 python3-venv python3-pip maven git openssh-client \
 && rm -rf /var/lib/apt/lists/*
USER jenkins
