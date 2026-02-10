# 백엔드 Dockerfile
FROM nvidia/cuda:12.1.1-runtime-ubuntu22.04

WORKDIR /workspace

# 기본 패키지 설치
RUN apt-get update && apt-get install -y \
    python3.11 \
    python3-pip \
    git \
    && rm -rf /var/lib/apt/lists/*

# Python 버전 확인
RUN python3 --version

# PyTorch 설치 (CUDA 12.1 호환)
RUN pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121

# 요구사항 파일 복사 및 설치
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 백엔드 코드 복사
COPY backend /workspace/backend
COPY data /workspace/data

# 포트 노출
EXPOSE 8000

# 애플리케이션 실행
CMD ["python3", "-m", "uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
