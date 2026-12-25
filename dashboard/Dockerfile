FROM python:3.11-slim
WORKDIR /app
RUN pip install --no-cache-dir pymongo pandas
COPY ekspor_data.py server.py ./
COPY web ./web
EXPOSE 8501
CMD ["python", "server.py"]
