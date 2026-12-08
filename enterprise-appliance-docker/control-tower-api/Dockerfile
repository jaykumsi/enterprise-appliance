FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY *.py ./
# The client program behind the page's "Run stream report" link (compose: additional_contexts clients=../clients).
COPY --from=clients stream_report.py ./
# The RDS loader students download from the RDS card's Python script tab.
COPY --from=clients rds_load_from_s3.py ./
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/health', timeout=4)"
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]
