FROM python:3.11-alpine
ENV PYTHONUNBUFFERED=1
WORKDIR /app
COPY alerter.py .
USER nobody
CMD ["python", "alerter.py"]
