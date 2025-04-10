FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1
ENV APP_HOME=/src
WORKDIR ${APP_HOME}

# Install system dependencies in a single RUN command
RUN apt-get update && apt-get install -y --no-install-recommends \
    libglib2.0-dev \
    libpango-1.0-0 \
    libpangoft2-1.0-0 \
    libcairo2 \
    gobject-introspection \
    libcairo2-dev \
    fonts-freefont-ttf \
    default-libmysqlclient-dev \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy dependency files and install Python dependencies
COPY requirements.txt requirements.dev.txt ${APP_HOME}/
RUN pip install --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt && \
    if [ "$DEV" = "true" ]; then pip install --no-cache-dir -r requirements.dev.txt; fi

# Copy application source code
COPY . ${APP_HOME}

# Create Django user, group, and set permissions
RUN addgroup --system django && \
    adduser --system --ingroup django django && \
    mkdir -p ${APP_HOME}/static && \
    chown django:django ${APP_HOME}/static && \
    chmod 775 ${APP_HOME}/static && \
    chown -R django:django ${APP_HOME}

# Copy entrypoint script and set permissions
COPY --chown=django:django ./scripts/entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

# Switch to Django user and define entrypoint
USER django
ENTRYPOINT ["/entrypoint.sh"]