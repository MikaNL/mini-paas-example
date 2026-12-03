FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app
COPY app.py .

# Run as a normal user (the panel would use uid 1000 anyway for a root image).
USER 1000

# The panel passes $PORT (Port setting, else this EXPOSE port, else 3000).
EXPOSE 8000
CMD ["python", "app.py"]
