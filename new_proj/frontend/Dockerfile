# 프론트엔드 Dockerfile
FROM python:3.11-slim

WORKDIR /workspace

# 기본 패키지 설치
RUN apt-get update && apt-get install -y \
    git \
    && rm -rf /var/lib/apt/lists/*

# Streamlit 및 의존성 설치
RUN pip install --no-cache-dir \
    streamlit==1.28.1 \
    requests==2.31.0 \
    pillow==10.1.0 \
    pandas==2.1.3

# 프론트엔드 코드 복사
COPY frontend /workspace/frontend

# Streamlit 설정
RUN mkdir -p ~/.streamlit && \
    echo "[client]" > ~/.streamlit/config.toml && \
    echo "showErrorDetails = true" >> ~/.streamlit/config.toml

# 포트 노출
EXPOSE 8501

# 애플리케이션 실행
CMD ["streamlit", "run", "frontend/app.py", "--server.port=8501", "--server.address=0.0.0.0"]
