FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN --mount=type=secret,id=ca_bundle,target=/etc/ssl/certs/ca-certificates.crt \
    python -m pip install --no-cache-dir -r requirements.txt

RUN useradd --create-home validator
COPY --chown=validator:validator .streamlit/config.toml .streamlit/config.toml
COPY --chown=validator:validator app.py .
COPY --chown=validator:validator src/ src/
USER validator

EXPOSE 8501
CMD ["python", "-m", "streamlit", "run", "app.py", "--server.address=0.0.0.0", "--server.headless=true", "--browser.gatherUsageStats=false"]
