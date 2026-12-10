# RSO Constitution Checker

An automated constitution compliance checker for Registered Student Organizations (RSOs) at the University of California, Berkeley.

Developed as part of an ASUC Senate committee initiative to simplify the constitution review process and help student organizations identify missing or incomplete required clauses.

## Overview

The RSO Constitution Checker allows student organizations to upload their constitutions and receive a detailed compliance report based on UC Berkeley's required constitution clauses.

The application supports the 2026–2027 constitution requirements and accounts for whether an organization is ASUC-sponsored.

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

## Project Structure

```text
rso-checker/
├── checker/
│   ├── checker.py
│   └── document_reader.py
├── requirements/
│   └── 2026-27.json
├── samples/
├── static/
│   └── style.css
├── templates/
│   ├── index.html
│   └── results.html
├── tests/
│   ├── test_app.py
│   ├── test_checker.py
│   ├── test_compliance.py
│   └── test_document_security.py
├── app.py
├── Dockerfile
├── requirements.txt
├── requirements-dev.txt
├── README.md
└── SECURITY.md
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
  -p 127.0.0.1:8080:8080 \
  rso-checker:local
```

Open http://localhost:8080 in your browser.

The production container uses Gunicorn and runs as a non-root user.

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

Production deployment to UC Berkeley infrastructure is pending.

## License

Project licensing is pending confirmation by the project maintainers. Third-party dependencies remain subject to their respective licenses.