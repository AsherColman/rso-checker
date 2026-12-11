FROM python:3.13-slim-trixie

# Python environment settings
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Update operating system packages
RUN apt-get update && \
    apt-get upgrade -y && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy dependency requirements
COPY requirements.txt .

# Install and validate Python dependencies
# Remove unnecessary ISO Schematron resources before committing the layer
RUN python -m pip install --no-cache-dir --upgrade pip==26.3.1 && \
    python -m pip install --no-cache-dir -r requirements.txt && \
    python -m pip check && \
    rm -rf /usr/local/lib/python3.13/site-packages/lxml/isoschematron && \
    python -c "import importlib.util; assert importlib.util.find_spec('lxml.isoschematron') is None" && \
    python -c "from lxml import etree; from docx import Document" && \
    python -m pip uninstall -y pip && \
    rm -rf /usr/local/lib/python3.13/ensurepip

# Copy application files
COPY app.py .
COPY checker/ ./checker/
COPY requirements/ ./requirements/
COPY templates/ ./templates/
COPY static/ ./static/

# Create a non-root application user with a consistent UID and GID
RUN groupadd --system --gid 999 appuser && \
    useradd --system --uid 999 --gid appuser \
    --create-home --home-dir /home/appuser appuser

ENV HOME=/home/appuser

USER appuser

# Container health check port
EXPOSE 8080

# Container health check
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/health', timeout=3).close()" || exit 1

# Start the production web server
CMD ["gunicorn", "--bind", "0.0.0.0:8080", "--workers", "2", "--timeout", "60", "--max-requests", "500", "--max-requests-jitter", "50", "--access-logfile", "-", "--error-logfile", "-", "app:app"]