FROM python:3.13-slim

ENV PYTHONUNBUFFERED=1
WORKDIR /srv

COPY ui/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY ui ./ui
COPY .streamlit/config.toml ./.streamlit/config.toml

RUN useradd --create-home appuser
USER appuser

CMD ["sh", "-c", "exec streamlit run ui/streamlit_app.py --server.address=0.0.0.0 --server.port=${PORT:-8080} --server.headless=true --browser.gatherUsageStats=false"]