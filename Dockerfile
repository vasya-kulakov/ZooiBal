FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirments.txt ./requirments.txt
RUN pip install --no-cache-dir --disable-pip-version-check -r requirments.txt

COPY API ./API
COPY Database ./Database

EXPOSE 8000

CMD ["uvicorn", "API.main:app", "--host", "0.0.0.0", "--port", "8000"]
