FROM python:latest

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# print straight to the docker logs
ENV PYTHONUNBUFFERED=1
