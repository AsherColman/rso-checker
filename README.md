# RSO Constitution Checker

An automated constitution compliance checker for Registered Student Organizations (RSOs) at the University of California, Berkeley.

Developed as part of an ASUC Senate committee initiative to simplify the constitution review process and help student organizations identify missing or incomplete required clauses.

## Overview

The RSO Constitution Checker allows student organizations to upload their constitutions and receive a detailed compliance report based on UC Berkeley's required constitution clauses.

The application supports the 2026-2027 constitution requirements and accounts for whether an organization is ASUC-sponsored.

This tool is intended to assist with constitution preparation and review. It does not replace official university review or approval.

## Features

- PDF, DOCX, and TXT document uploads
- Automated constitution clause matching
- Text normalization and similarity-based matching
- Conditional ASUC sponsorship requirements
- Dissolution clause validation
- Detailed compliance reports
- Required clause text and suggested corrections
- Responsive web interface
- Document processing and upload restrictions
- Docker-based deployment
- Automated testing on Windows and Linux
- Kubernetes deployment using Kustomize
- Replicated application deployment with automatic recovery
- Automated continuous integration using GitHub Actions

## Compliance Results

Each requirement receives one of four statuses:

| Status | Meaning |
|--------|---------|
| PASS | The required clause or an accepted version was detected. |
| FAIL | The required clause is missing or does not satisfy the automated checks. |
| REVIEW | Similar or potentially incomplete language was detected and requires manual review. |
| N/A | The requirement does not apply to the organization. |

## Technology Stack

- Python 3.13
- Flask
- Gunicorn
- pypdf
- python-docx
- HTML and CSS
- JSON
- pytest
- Docker
- Kubernetes
- Kustomize
- GitHub Actions


## Project Structure

```text
rso-checker/
|-- .github/
|   `-- workflows/
|       `-- ci.yml
|-- checker/
|   |-- checker.py
|   `-- document_reader.py
|-- k8s/
|   |-- deployment.yaml
|   |-- kustomization.yaml
|   |-- namespace.yaml
|   `-- service.yaml
|-- requirements/
|   `-- 2026-27.json
|-- samples/
|-- static/
|   `-- style.css
|-- templates/
|   |-- index.html
|   `-- results.html
|-- tests/
|   |-- test_app.py
|   |-- test_checker.py
|   |-- test_compliance.py
|   `-- test_document_security.py
|-- .dockerignore
|-- .gitignore
|-- app.py
|-- Dockerfile
|-- requirements.txt
|-- requirements-dev.txt
|-- README.md
|-- SECURITY.md
|-- THIRD_PARTY_NOTICES.md
`-- docs/licensing/
```

## Local Development

### Prerequisites

- Python 3.13
- Git
- Docker (optional for local development)

### Windows Setup

Create a virtual environment:

```powershell
python -m venv .venv
```

Activate the virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r requirements-dev.txt
```

Start the application:

```powershell
python app.py
```

Open http://127.0.0.1:5000 in your browser.

### Linux and macOS Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python app.py
```

## Docker

Build the production image:

```bash
docker build --pull -t rso-checker:local .
```

Run the container:

```bash
docker run --rm --name rso-checker \
  --memory=512m \
  --memory-swap=512m \
  --cpus=1.0 \
  --pids-limit=128 \
  --cap-drop=ALL \
  --security-opt=no-new-privileges \
  --read-only \
  --tmpfs /tmp:rw,noexec,nosuid,nodev,size=128m,mode=1777 \
  --tmpfs /home/appuser/.gunicorn:rw,noexec,nosuid,nodev,size=16m,uid=999,gid=999,mode=0700 \
  -p 127.0.0.1:8080:8080 \
  rso-checker:local
```

Open http://localhost:8080 in your browser.

The production container uses Gunicorn and runs as a non-root user.

## Kubernetes Deployment

The application supports local Kubernetes deployment using Docker Desktop and Kustomize.

### Prerequisites

- Docker Desktop with Kubernetes enabled
- A local kind-based Kubernetes cluster
- kubectl
- A locally built application image

### Build the Application Image

```powershell
docker build --pull -t rso-checker:local .
```

### Verify the Kubernetes Cluster

```powershell
kubectl config current-context
kubectl get nodes
```

The local deployment was validated using the Docker Desktop Kubernetes context and a single-node kind cluster.

### Import the Docker Image

For the tested Docker Desktop kind configuration, import the locally built image into the Kubernetes node's container runtime:

```powershell
cmd.exe /c "docker save rso-checker:local | docker exec -i desktop-control-plane ctr --namespace k8s.io images import -"
```

Verify that the image is available:

```powershell
docker exec desktop-control-plane crictl images
```

This import method is specific to the tested local cluster configuration.

### Validate the Kubernetes Configuration

```powershell
kubectl apply --dry-run=server -k k8s/
```

### Deploy the Application

```powershell
kubectl apply -k k8s/
```

Wait for the deployment to become ready:

```powershell
kubectl rollout status deployment/rso-checker -n rso-checker --timeout=120s
```

### Access the Application

Forward a local port to the Kubernetes Service:

```powershell
kubectl port-forward --address 127.0.0.1 service/rso-checker 8080:80 -n rso-checker
```

Open http://127.0.0.1:8080 in your browser.

The Service is internal to the Kubernetes cluster. Port forwarding provides local access without exposing the application publicly.

### Monitor the Deployment

```powershell
kubectl get deployments -n rso-checker
kubectl get pods -n rso-checker -o wide
kubectl get services -n rso-checker
kubectl get replicasets -n rso-checker
kubectl get endpointslices -n rso-checker
```

View application logs:

```powershell
kubectl logs -n rso-checker -l app=rso-checker --prefix=true --tail=50
```

### Deployment Configuration

The Kubernetes configuration includes:

- A dedicated application namespace
- Restricted Pod Security Standards
- Two application replicas
- An internal ClusterIP Service
- Rolling deployment updates
- Startup, readiness, and liveness probes
- CPU, memory, and ephemeral storage limits
- Non-root container execution
- A read-only root filesystem
- Restricted Linux capabilities
- Seccomp runtime filtering
- Disabled service account token mounting
- Dedicated temporary storage volumes

### Local Kubernetes Validation

The following capabilities were successfully tested:

- Application deployment and startup
- Website access through port forwarding
- Horizontal scaling from one to two replicas
- Automatic pod replacement following pod deletion
- Service load balancing across two replicas
- Rolling updates
- Runtime security restrictions on both replicas
- Valid PDF processing after filesystem hardening
- Invalid PDF rejection after filesystem hardening

A load-balancing test returned 100 successful HTTP responses, with requests distributed across both application replicas.

The local environment uses a single Kubernetes node. Multiple replicas provide pod-level redundancy but do not provide protection against node failure.

NetworkPolicy enforcement, public ingress, HTTPS, and production infrastructure configuration remain pending.

### Remove the Local Deployment

To remove the application and its dedicated namespace:

```powershell
kubectl delete -k k8s/
```

This command removes the Kubernetes resources defined by the application configuration.

## Continuous Integration

GitHub Actions provides automated validation of repository changes.

The workflow is defined in:

```text
.github/workflows/ci.yml
```

The workflow runs on pushes to the main branch, pull requests targeting the main branch, and manual workflow execution.

The continuous integration pipeline includes:

- Automated Python tests on Windows
- Automated Python tests on Linux
- Python dependency compatibility validation
- Production Docker image builds
- Container startup and health verification
- Homepage verification
- Non-root execution verification
- Runtime package management tool verification
- Container log collection and cleanup

The updated workflow completed successfully across all four jobs. It also verifies UID/GID 999:999, read-only application storage, writable temporary storage, Linux process restrictions, and five HTTP upload scenarios. An independent Kubernetes job renders manifests and validates them against a temporary cluster using server-side dry runs and Restricted Pod Security Admission. GitHub Actions references are pinned to full commit SHAs and workflow permissions are read-only.

The current pipeline performs continuous integration only. Automated container publishing and continuous deployment have not yet been configured.

## Automated Testing

Install the development dependencies and run:

```bash
python -m pytest tests -v
```

The test suite covers:

- Constitution clause matching
- Text normalization
- Compliance accuracy
- ASUC sponsorship requirements
- Dissolution clause validation
- PDF and Word document extraction
- Malformed document handling
- Document processing limits
- Website integration
- HTTP security headers
- Application health checks

The repository contains 61 automated tests, including one optional integration test requiring a private constitution that is not distributed with the repository.

Expected results for a standard clone:

```text
60 passed, 1 skipped
```

## Health Check

The application provides a health endpoint at:

```text
GET /health
```

Expected response:

```json
{
  "status": "healthy"
}
```

## Updating Constitution Requirements

Constitution requirements are stored separately from the application logic in:

```text
requirements/2026-27.json
```

When UC Berkeley publishes updated requirements:

1. Obtain the official updated constitution requirements.
2. Create or update the appropriate JSON requirements file.
3. Update the checker's requirements file selection.
4. Review conditional requirements and matching logic.
5. Update and run the automated tests.
6. Rebuild and validate the production image.

Requirements should always be verified against official university guidance before deployment.

## Privacy and Security

Uploaded documents are processed using temporary storage and are not intentionally retained by the application after processing.

Private student organization constitutions must not be committed to the repository.

See [SECURITY.md](SECURITY.md) for security controls, known limitations, and maintenance recommendations.

## Known Limitations

- Scanned PDFs without readable text are not supported.
- Password-protected PDFs are not supported.
- Unusual document formatting may affect text extraction.
- Similarity-based matching cannot guarantee legal or administrative compliance.
- Automated matching may not detect contradictory language elsewhere in a constitution.
- Manual review may be required for ambiguous or incomplete clauses.
- Requirements must be maintained as university policies change.

## Project Status

The application has been developed and tested locally on Windows and Linux.

Completed implementation milestones:

- Constitution compliance checking engine
- PDF, DOCX, and TXT document processing
- Flask web application
- Automated compliance and security testing
- Hardened Docker production image
- GitHub repository and continuous integration
- Local Kubernetes deployment
- Horizontal scaling and automatic pod recovery
- Service load balancing
- Rolling deployment updates
- Kubernetes runtime security hardening

Remaining deployment milestones:

- Confirm the hosting environment and obtain deployment approval.
- Review security findings, licensing obligations and the exact image intended for deployment.
- Configure appropriate HTTPS, access controls, network restrictions and resource limits.
- Deploy and verify the application in the approved environment.

Registry integration and automated deployment are optional, depending on the hosting environment.

The application currently operates in a local development environment and has not been publicly deployed.

## License

Project licensing is pending confirmation by the project maintainers. Third-party dependencies remain subject to their respective licenses. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and the inventories in `docs/licensing/`. Distribution review remains pending.
