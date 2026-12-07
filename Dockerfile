FROM python:3.12-slim
WORKDIR /app
COPY engine/ /app/
COPY mobile/ /app/mobile/
RUN useradd --create-home appuser
USER appuser
ENV BIND=0.0.0.0 PORT=8080 PYTHONUNBUFFERED=1
EXPOSE 8080
CMD ["python","server.py"]
