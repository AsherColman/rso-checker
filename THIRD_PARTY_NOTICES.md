
# Third-Party Notices and Licensing Inventory

## Purpose

The RSO Constitution Checker uses third-party Python packages,
native libraries, and operating system components.

This document records identified third-party licenses, dependency
versions, licensing-related modifications, and outstanding
distribution requirements.

It is not a substitute for the original license texts and does not
constitute a determination of full licensing compliance.

## Reviewed Container Image

- Image: rso-checker:license-candidate
- Image ID: 3a7599b95652
- Platform: linux/amd64
- Base image: python:3.13-slim-trixie
- Python version: 3.13.18
- Review date: December 11, 2026

The dependency inventories in docs/licensing correspond to this
reviewed candidate image. Future builds may contain different
operating system package versions and require updated inventories.

## Python Dependencies

| Package | Version | Primary License |
| --- | --- | --- |
| Flask | 3.1.3 | BSD-3-Clause |
| Jinja2 | 3.1.6 | BSD-3-Clause |
| MarkupSafe | 3.0.4 | BSD-3-Clause |
| Werkzeug | 3.1.9 | BSD-3-Clause |
| blinker | 1.9.0 | MIT |
| cffi | 2.1.1 | MIT-0 |
| click | 8.5.1 | BSD-3-Clause |
| cryptography | 51.0.1 | Apache-2.0 OR BSD-3-Clause |
| gunicorn | 27.0.1 | MIT |
| itsdangerous | 2.2.0 | BSD-3-Clause |
| lxml | 6.2.1 | BSD-3-Clause |
| pycparser | 3.12 | BSD-3-Clause |
| pypdf | 7.3.1 | BSD-3-Clause |
| python-docx | 1.2.0 | MIT |
| typing_extensions | 4.16.0 | PSF-2.0 |

These primary licenses do not necessarily cover every component
bundled within each package.

Original Python package license files are retained under:

    /usr/local/lib/python3.13/site-packages/

Package-specific license files and additional notices must be
preserved when applicable.

## Python Runtime

The container includes CPython 3.13.18.

Python is distributed under the Python Software Foundation
license and additional licenses applicable to incorporated code.

The Python runtime license file is located at:

    /usr/local/lib/python3.13/LICENSE.txt

## Bundled Native Libraries

Certain Python packages include compiled third-party libraries.

The reviewed lxml license documentation identifies components
including:

- libxml2
- libxslt
- libexslt
- zlib
- libiconv

The cryptography package also includes an OpenSSL implementation.

These components have their own license terms. Their exact
versions, applicable notices, source availability, and any
relinking requirements must be evaluated independently.

In particular, LGPL obligations associated with bundled native
libraries require further review before distribution.

## ISO Schematron Removal

The application does not require the lxml ISO Schematron module.

The production Dockerfile removes:

    /usr/local/lib/python3.13/site-packages/lxml/isoschematron

Removal occurs in the same Docker build instruction that installs
the Python dependencies, preventing the removed files from being
retained in that dependency installation layer.

Validation performed on the reviewed candidate:

- ISO Schematron module is not importable.
- All 14 filesystem layers listed in the exported image manifest
  were inspected for the excluded resource paths.
- No matching filesystem entries were found.
- All 61 automated regression tests passed.
- Manual PDF, DOCX, and TXT processing tests were reported as passed.
- Existing lxml and python-docx functionality remained operational
  in the tested application workflows.

The layer inspection was limited to filesystem entry names and
does not establish the absence of equivalent content embedded
inside other files.

Original lxml license documentation is retained.

The lxml package has been modified by removing an optional module.
Its installed package metadata may still reference removed files.

## Debian Operating System Components

The container uses a Debian Trixie-based Python image.

Debian packages are distributed under various licenses, including
permissive licenses, GPL licenses, and LGPL licenses.

Package copyright and licensing documentation is generally
available under:

    /usr/share/doc/

Common Debian license texts are generally available under:

    /usr/share/common-licenses/

The exact installed binary package versions and corresponding
source package versions are recorded in:

    docs/licensing/debian-packages.tsv

The presence of these files does not independently establish
that all applicable distribution obligations have been satisfied.

## Dependency Inventories

The following files record the reviewed runtime dependencies:

- docs/licensing/python-packages.txt
- docs/licensing/debian-packages.tsv

These inventories are not exhaustive software bills of materials.
They may not identify all bundled native libraries or components
retained in inherited image layers.

## Distribution Requirements

Before distributing the application container to other parties:

- Confirm authorization to distribute the application source code.
- Determine the appropriate license for the application itself.
- Preserve applicable third-party copyright and license notices.
- Review applicable GPL and LGPL obligations.
- Identify and retain required corresponding source materials.
- Establish an appropriate source delivery or access mechanism.
- Review applicable native library modification and relinking
  requirements.
- Confirm acceptance of remaining security findings.
- Update dependency inventories for the actual distributed image.

The application's own license is a separate question from the
licenses of third-party components included in its container.

## Current Status

Technical testing of the reviewed candidate image is complete.

Third-party licensing and distribution review remains incomplete.

Registry publication and external container distribution are
pending resolution of the outstanding requirements and approval
from the appropriate project maintainers.
