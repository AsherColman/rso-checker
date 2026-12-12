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
- Removal of unused lxml ISO Schematron resources
- Exclusion of development dependencies and test files

The recommended local container configuration also includes:

- 512 MiB memory limit
- 1 CPU limit
- 128 process limit
- Dropped Linux capabilities
- Disabled privilege escalation
- Read-only root filesystem with dedicated writable temporary mounts

Equivalent controls should be configured in the production Kubernetes environment.

## Kubernetes Security

The local Kubernetes deployment implements additional infrastructure-level security controls.

### Namespace Security

The application operates within a dedicated namespace configured to enforce, audit, and warn against violations of the Kubernetes Restricted Pod Security Standard.

### Container Runtime Security

The Kubernetes Deployment configures:

- Non-root execution using UID 999 and GID 999
- Filesystem group 999
- Read-only root filesystem
- Removal of all Linux capabilities
- Disabled privilege escalation
- RuntimeDefault seccomp profile
- Disabled automatic service account token mounting

### Resource Restrictions

Resource allocations are configured per application container:

| Resource | Request | Limit |
|----------|---------|-------|
| CPU | 100m | 1 CPU |
| Memory | 128 MiB | 512 MiB |
| Ephemeral storage | 64 MiB | 256 MiB |

Dedicated temporary volumes are configured:

| Mount Path | Volume Size Limit | Purpose |
|------------|-------------------|---------|
| /tmp | 128 MiB | Temporary document processing |
| /home/appuser/.gunicorn | 16 MiB | Gunicorn runtime socket |

Both volumes use Kubernetes emptyDir storage and are removed when their associated pod is removed.

These resource limits are preliminary and should be evaluated under realistic workloads before production deployment. Ephemeral storage limits are not guaranteed to act as immediate filesystem quotas.

### Runtime Security Verification

Verification date: December 11, 2026

Both application replicas were independently inspected to confirm:

- Non-root runtime identity
- Read-only application filesystem enforcement
- Successful temporary file creation and deletion
- Successful Gunicorn runtime socket creation
- Empty Linux capability sets
- NoNewPrivs enabled
- Active seccomp filtering
- Absence of the Kubernetes service account token

All runtime security checks passed on both replicas.

A valid PDF upload returned HTTP 200, and an invalid PDF upload returned HTTP 400 following filesystem hardening.

Both application replicas remained healthy with zero container restarts following these tests.

The remaining manual document regression tests have been deferred.

### Availability and Recovery

The local Kubernetes deployment maintains two application replicas and includes:

- Startup probes
- Readiness probes
- Liveness probes
- Automatic pod replacement
- Rolling updates
- Service load balancing
- Graceful termination configuration

Deployment startup, pod replacement, rolling updates, and Service load balancing were successfully tested in the local environment. Health probes were observed operating successfully.

Continuous HTTP availability was not independently measured during the rolling update. The single-node cluster also does not provide node-level high availability.

### Network Security

The local application uses an internal ClusterIP Service and is accessed through port forwarding bound to localhost.

The local Docker Desktop cluster uses Kindnet:

```text
kindest/kindnetd:v20260528-9350166c
```

NetworkPolicy enforcement has not been verified for this networking implementation. No application NetworkPolicies have been applied.

Network isolation is deferred until production infrastructure configuration.

Production deployment should use a networking implementation with verified NetworkPolicy enforcement and restrict unnecessary inbound and outbound traffic.

## Continuous Integration Security

The updated four-job CI workflow passed on Windows and Linux, with 60 tests passed and one expected private-fixture skip on each platform. All five HTTP upload tests passed in the hardened Docker container. Runtime assertions verified UID/GID 999:999, excluded modules, required document processing imports, read-only application storage, writable temporary storage, empty capability sets, NoNewPrivs and active seccomp filtering.

A temporary Kubernetes cluster successfully validated the manifests and Restricted Pod Security Admission using server-side dry runs. This does not constitute a live Kubernetes application deployment test.

Action references are pinned to full commit SHAs and workflow permissions are read-only. Automated vulnerability scanning is deferred; manual scans remain part of maintenance and deployment review.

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

Hardened image identifier: `048b882df19b`. A subsequent scan of the ISO Schematron cleanup candidate (`3a7599b95652`) on December 11, 2026 reported the same severity totals. These results do not establish the vulnerability status of later CI builds.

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
- Production ingress, HTTPS, network restrictions, and rate limiting require separate configuration and validation.
- Local Kubernetes security verification does not establish production infrastructure security.
- NetworkPolicy enforcement has not been verified in the local Kubernetes environment.
- Multiple application replicas on a single node do not provide node-level high availability.
- Kubernetes resource limits require additional workload testing.
- Full post-hardening document regression testing in Kubernetes remains pending; Docker HTTP integration tests have passed.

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
10. Verify Kubernetes security controls after deployment configuration changes.
11. Validate NetworkPolicy enforcement in the production environment.
12. Review container resource allocations using realistic workloads.
13. Scan the exact container images intended for production deployment.
14. Review continuous integration and deployment workflow permissions.
15. Complete third-party licensing and distribution requirements before publishing production images.

## Reporting a Vulnerability

Security concerns should be reported privately to the project maintainers or the responsible university security team.

Do not publish sensitive vulnerability details, private constitutions, credentials, or other confidential information in public GitHub issues.

A designated security reporting contact should be established before production deployment.
