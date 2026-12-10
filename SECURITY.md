# Security Policy

## Overview

The RSO Constitution Checker processes user-uploaded documents. Because uploaded documents may contain untrusted or malformed content, document processing security is an important part of the application design.

## Application Security Controls

The application implements the following controls:

- Restricted file extensions: PDF, DOCX, and TXT
- Maximum upload request size of 10 MB
- Maximum extracted text length of 100,000 characters
- Maximum PDF length of 100 pages
- Rejection of password-protected PDFs
- Maximum Word document decompressed size of 50 MB
- Maximum Word archive entry count of 1,000
- Word table nesting restrictions
- Temporary file storage and cleanup
- Controlled application error handling
- HTML template autoescaping
- HTTP security headers
- Disabled debug mode during normal production operation

## Container Security

The production Docker image includes:

- Python 3.13 on Debian Trixie Slim
- Operating system package updates during image builds
- Pinned Python dependencies
- Dependency compatibility validation
- A non-root application user
- Gunicorn as the production web server
- Container health checks
- Removal of pip and ensurepip from the runtime filesystem
- Exclusion of development dependencies and test files

The recommended local container configuration also includes:

- 512 MiB memory limit
- 1 CPU limit
- 128 process limit
- Dropped Linux capabilities
- Disabled privilege escalation

Equivalent controls should be configured in the production Kubernetes environment.

## Vulnerability Assessment

Assessment date: December 10, 2026

The Docker image was evaluated using Docker Scout. Python production dependencies were also evaluated using pip-audit before removal of the runtime package installation tools.

### Docker Scout Results

| Severity | Initial Image | Hardened Image |
|----------|--------------:|---------------:|
| Critical | 0 | 0 |
| High | 12 | 1 |
| Medium | 8 | 1 |
| Low | 41 | 27 |
| Total | 61 | 29 |

Final scanned image identifier: `048b882df19b`

The hardening process reduced the reported vulnerability count by approximately 52.5% and high-severity findings by approximately 91.7%.

The Python production dependency audit reported no known vulnerabilities at the time of assessment.

These results represent a point-in-time assessment and do not guarantee the absence of vulnerabilities.

## Known Remaining Vulnerabilities

The remaining Docker Scout findings were associated with underlying Debian operating system packages.

The most significant remaining findings were:

| Package | CVE | Severity | Fix Availability |
|---------|-----|----------|------------------|
| Perl | CVE-2026-148636 | High | No fix reported |
| tar | CVE-2025-45582 | Medium | No fix reported |

An additional 27 low-severity findings were reported.

The application does not directly invoke Perl or tar during normal document processing. However, this does not establish that the reported vulnerabilities are unexploitable.

Remaining findings should be reviewed against university security requirements before production deployment.

## Security Limitations

- Document parsers may consume significant resources when processing malicious or unusually complex documents.
- File size and text limits do not eliminate all denial-of-service risks.
- Document parsing libraries and operating system packages may contain undiscovered vulnerabilities.
- Temporary file cleanup may not complete during abrupt process termination.
- Automated compliance results do not guarantee official constitution approval.
- Production ingress, HTTPS, network restrictions, rate limiting, and Kubernetes security settings require separate configuration and validation.

## Data Handling

Uploaded documents are temporarily stored for processing.

The application does not intentionally maintain a database or permanent archive of uploaded constitutions.

Private student organization documents must not be included in:

- Git commits
- Public repositories
- Docker images
- Shared automated test fixtures
- Public issue reports

Infrastructure-level logging, temporary storage, and data retention policies should be reviewed before production deployment.

## Maintenance Recommendations

Project maintainers should:

1. Regularly review Python dependency updates.
2. Rebuild Docker images using updated base images.
3. Run dependency vulnerability audits.
4. Scan rebuilt images with Docker Scout or an equivalent tool.
5. Run the complete automated test suite after changes.
6. Review newly disclosed vulnerabilities affecting document processing.
7. Verify production resource limits and security settings.
8. Update constitution requirements when official policies change.
9. Document unresolved security findings and mitigation decisions.

## Reporting a Vulnerability

Security concerns should be reported privately to the project maintainers or the responsible university security team.

Do not publish sensitive vulnerability details, private constitutions, credentials, or other confidential information in public GitHub issues.

A designated security reporting contact should be established before production deployment.