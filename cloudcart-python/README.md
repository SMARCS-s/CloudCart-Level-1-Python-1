# cloudcart-python

The CloudCart product API for the **Python (Django)** team. This is the app repo for **CloudCart Level 1**, a
first DevOps project: put a small API in a container, run it on one AWS server, and make every merge
to `main` test, build and deploy it automatically.

## What is here

- A Django REST API with `GET /health/` and `GET`/`POST /api/products/`. Data is stored in SQLite on a Docker volume, so it survives a redeploy. A server database is a stretch goal.
- `Dockerfile` and `docker-compose.yml`: build and run the app in a container
- `.github/workflows/cicd.yml`: GitHub Actions pipeline. Tests on every pull request; on merge to `main` it builds the image,
  pushes it to Docker Hub and deploys it to the server over SSH
- `.github/workflows/rollback.yml`: redeploys an older image by hand
- `Jenkinsfile`: the same pipeline for Jenkins, if the team uses Jenkins instead of GitHub Actions
- `deploy/jenkins/`: a Dockerfile and compose file to run Jenkins on a laptop
- `docker-compose.postgres.yml`: runs the app with a PostgreSQL database (backlog story CC-11)
- `deploy/setup-ec2.sh`: installs Docker on a new EC2 server

| Item | Value |
| --- | --- |
| Stack | Python 3.12, Django, Django REST Framework, Gunicorn, SQLite (PostgreSQL optional) |
| Container port | 8000 |
| Health check | `/health/` |
| API | `GET` and `POST /api/products/` |

## 1. Run it on your laptop

```
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python cloudcart/manage.py migrate
python cloudcart/manage.py runserver
python cloudcart/manage.py test
```

Open http://localhost:8000/health/ and http://localhost:8000/api/products/.

## 2. Run it in Docker

```
docker compose up --build
```

## 3. Put it on AWS (one EC2 server)

1. Create a free Docker Hub account and an access token (Account settings > Security).
2. In AWS, launch one EC2 instance: Amazon Linux 2023, a free-tier eligible size (t2.micro or t3.micro),
   and a new key pair. Security group: allow port 80 from anywhere and port 22 (SSH).
3. SSH in and run `deploy/setup-ec2.sh` to install Docker. Log out and back in.
4. Run the container by hand once to prove it works:
   `docker run -d --name cloudcart -p 80:8000 <your-dockerhub-user>/cloudcart-python:latest` (after your first push).
5. Add the repository secrets listed at the top of `cicd.yml` (Settings > Secrets and variables > Actions).
6. Merge a change to `main` and watch the three jobs (test, build-and-push, deploy) turn green.
7. Open `http://<EC2 public IP>/health/` in a browser.

## Add a database (story CC-11)

The app uses SQLite by default. It switches to PostgreSQL when the `DB_HOST` environment variable is set.

1. Locally: `DB_PASSWORD=choose-a-password docker compose -f docker-compose.postgres.yml up --build`,
   then add a product and check it is still there after `docker compose -f docker-compose.postgres.yml restart`.
2. On the server: add a repository secret `DB_PASSWORD` (letters and numbers only). When that secret exists,
   the `cicd.yml` and `rollback.yml` deploy steps also start a PostgreSQL container with a Docker volume and
   point the app at it. When it does not exist, the app keeps using SQLite.
3. Merge a change, open the products API, add a product, redeploy, and show the product is still there.
4. Jenkins teams: the `Jenkinsfile` deploys the SQLite version. Use the deploy script in `cicd.yml` as the
   reference and add the same lines to the Jenkinsfile deploy stage, with the password in a Jenkins credential.

## 4. Roll back

Actions tab > Rollback > Run workflow, then paste an older commit id as the tag.

## Using Jenkins instead of GitHub Actions

Pick ONE pipeline tool. If the team chooses Jenkins, delete the `.github/workflows` folder (or leave it unused)
and use the `Jenkinsfile`. The stages are the same: test, build and push the image to Docker Hub, deploy over SSH.

1. Start Jenkins on a laptop: `cd deploy/jenkins && docker compose up -d --build`, then open
   http://localhost:8081 and unlock it with
   `docker compose exec jenkins cat /var/jenkins_home/secrets/initialAdminPassword`.
   Install the suggested plugins and create an admin user. (Port 8081 so it does not clash with the app.)
2. Add credentials (Manage Jenkins > Credentials > Global), using these exact IDs:
   `dockerhub` (username with password: Docker Hub user and access token), `ec2-ssh` (SSH username with
   private key: `ec2-user` and the .pem contents), `ec2-host` (secret text: the EC2 public IP), `django-secret-key` (secret text: any long random string).
3. New Item > Multibranch Pipeline > add your GitHub repo as the Branch Source (a public repo needs no
   credentials) > Build Configuration "by Jenkinsfile" > Scan Multibranch Pipeline Triggers: periodically,
   every 1 minute. Jenkins on a laptop cannot receive GitHub webhooks, so it polls instead.
4. Pull requests and branches run the Test stage. Merging to `main` also builds, pushes and deploys.
5. Roll back: open the `main` job > Build with Parameters > enter an older commit id as `ROLLBACK_TAG`.

Jenkins can also run on a second EC2 server instead of a laptop, but a free-tier micro instance is very slow
for Jenkins. The laptop route is easier for a one-week sprint.

## Secrets and safety

- Never commit passwords, tokens, keys or `.pem` files. Use GitHub repository secrets (or Jenkins credentials).
- SSH (port 22) has to be reachable for the deploy job. Keep key-only login, and stop the instance when
  you are not working.
- Stop or terminate the EC2 instance after the demo so it does not use up your free-tier hours.

## Stretch goals (only after the core path works)

++++++++++++++++++++++++++++++++++
***************************

- Terraform for the EC2 server and security group
- Trivy image scan in the pipeline
- An Application Load Balancer in front of the server
- Move the image from Docker Hub to Amazon ECR
- Move the database from a container to Amazon RDS (free tier)
+++++++++++++++
