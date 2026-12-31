FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY backend backend
COPY frontend frontend
RUN useradd -m app && chown app /app
USER app
CMD ["uvicorn","backend.app:app","--host","0.0.0.0"]
