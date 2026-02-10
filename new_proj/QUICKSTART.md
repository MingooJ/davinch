# NuScenes Image Transformer - 빠른 시작 가이드

## 📋 목차
1. [5분 안에 시작](#5분-안에-시작)
2. [상세 가이드](#상세-가이드)
3. [일반적인 문제 해결](#문제-해결)

---

## 5분 안에 시작

### 요구사항 확인
```bash
# Python 버전 확인 (3.9+)
python --version

# GPU 확인 (NVIDIA CUDA 11.8+)
nvidia-smi
```

### 설치 및 실행

**방법 1: Docker (권장, 가장 간단)**
```bash
# 1. 저장소 클론
git clone <repo-url>
cd new_proj

# 2. 모든 서비스 실행
docker-compose up

# 3. 브라우저에서 열기
# http://localhost:8501 (UI)
# http://localhost:8000 (API)
```

**방법 2: 로컬 설치 (고급)**
```bash
# 1. 저장소 클론
git clone <repo-url>
cd new_proj

# 2. Python 가상환경 생성
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. 의존성 설치
pip install -r backend/requirements.txt
pip install streamlit

# 4. 터미널 4개 열기 및 각각 실행:

# 터미널 1: Ollama 시작
ollama serve

# 터미널 2: FastAPI 백엔드
cd backend && python main.py

# 터미널 3: Streamlit 프론트엔드
streamlit run frontend/app.py

# 4. 브라우저에서 http://localhost:8501 열기
```

---

## 상세 가이드

### 시스템 요구사항

#### 최소 사양
- **GPU**: NVIDIA RTX 3060 (12GB VRAM)
- **CPU**: 8 코어
- **RAM**: 16GB
- **스토리지**: 50GB SSD
- **OS**: Linux, macOS, Windows 11

#### 권장 사양
- **GPU**: NVIDIA RTX 4090 (24GB VRAM) 또는 RTX 6000
- **CPU**: 16+ 코어
- **RAM**: 32GB
- **스토리지**: NVMe SSD 100GB+

### 단계별 설치 (Docker)

#### 1단계: 사전 요구사항
```bash
# Docker 설치 (https://www.docker.com/products/docker-desktop)
docker --version

# Docker Compose 설치
docker-compose --version

# NVIDIA Container Runtime (GPU 사용 시)
# https://github.com/NVIDIA/nvidia-docker
```

#### 2단계: 저장소 준비
```bash
# 클론
git clone <repository-url>
cd new_proj

# 구조 확인
tree -L 2
#output:
# new_proj/
# ├── backend/
# ├── frontend/
# ├── data/
# ├── docker-compose.yml
# └── README.md
```

#### 3단계: 실행
```bash
# 모든 서비스 실행
docker-compose up -d

# 진행 상황 확인
docker-compose logs -f

# 각 서비스 상태 확인
docker ps
```

#### 4단계: 접근
```bash
# 프론트엔드 (Streamlit)
# http://localhost:8501

# API (FastAPI)
# http://localhost:8000

# Swagger 문서
# http://localhost:8000/docs

# 벡터 DB (Qdrant)
# http://localhost:6333

# Ollama
# http://localhost:11434
```

### 단계별 설치 (로컬)

#### 1단계: 사전 요구사항
```bash
# Python 3.9+ 설치

# CUDA 11.8+ 설치 (GPU 사용 시)
# https://developer.nvidia.com/cuda-downloads

# Git 설치
```

#### 2단계: 저장소 준비
```bash
git clone <repository-url>
cd new_proj
```

#### 3단계: Ollama 설치 (LLM 서버)
```bash
# Ollama 다운로드 및 설치
# https://ollama.ai

# 터미널에서 실행
ollama serve

# 다른 터미널에서 모델 다운로드
ollama pull mistral
ollama pull nomic-embed-text  # 임베딩 모델
```

#### 4단계: Qdrant 실행 (벡터 DB)
```bash
# Qdrant 다운로드
# https://qdrant.tech/
# 또는 Docker로 실행
docker run -p 6333:6333 qdrant/qdrant:latest
```

#### 5단계: 백엔드 설정
```bash
# 터미널 1: 가상환경 생성
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 의존성 설치
pip install -r requirements.txt

# 서버 시작
python main.py
# 출력: INFO:     Uvicorn running on http://0.0.0.0:8000
```

#### 6단계: 프론트엔드 설정
```bash
# 터미널 2: 프론트엔드 실행
pip install streamlit
streamlit run frontend/app.py

# 브라우저 자동 열림: http://localhost:8501
```

#### 7단계: 테스트
```bash
# 터미널 3: 테스트 실행
cd ..
python test_quick.py
```

---

## 사용 방법

### GUI를 통한 사용 (권장)

1. **이미지 업로드**
   - nuscenes 이미지 선택
   - 또는 테스트 이미지 생성

2. **변환 조건 설정**
   ```
   원본: "맑은 날씨, 낮 12시"
   목표: "비 오는 저녁, 18시"
   장면: "고속도로, 3차선"
   ```

3. **고급 설정 (선택)**
   - 변환 강도: 0.3-1.0
   - 스텝 수: 20-100
   - 시드: 재현성을 위해 고정

4. **변환 실행**
   - 버튼 클릭
   - 1-5분 대기

5. **결과 다운로드**

### API를 통한 사용

```python
import requests
from PIL import Image
import io

API_URL = "http://localhost:8000"

# 1. 이미지 업로드
with open("my_image.png", "rb") as f:
    files = {"file": f}
    resp = requests.post(f"{API_URL}/api/upload-image", files=files)
    image_id = resp.json()["image_id"]

# 2. 변환 요청
payload = {
    "source_condition": "맑은 날씨, 낮",
    "target_condition": "비 오는 저녁",
    "scene_context": "고속도로",
    "strength": 0.75,
    "num_inference_steps": 50
}
resp = requests.post(
    f"{API_URL}/api/generate-transformation",
    params={"image_id": image_id},
    json=payload
)
result = resp.json()

# 3. 결과 다운로드
if result["status"] == "completed":
    img_resp = requests.get(f"{API_URL}{result['output_image_url']}")
    output = Image.open(io.BytesIO(img_resp.content))
    output.save("transformed.png")
```

### 배치 처리 (여러 이미지)

```bash
# 디렉토리의 모든 이미지 변환
python backend/batch_transform.py \
    --input-dir ./my_images \
    --output-dir ./results \
    --transformations config.json
```

---

## 문제 해결

### GPU 메모리 부족

**증상**: `RuntimeError: CUDA out of memory`

**해결방법**:
```bash
# 1. Streamlit에서 변환 강도 낮추기
#    변환 강도: 0.3-0.5 (기본: 0.75)

# 2. 스텝 수 줄이기
#    생성 스텝: 20-30 (기본: 50)

# 3. 더 작은 모델로 변경
#    backend/requirements.txt 수정:
#    stabilityai/stable-diffusion-2-1-base  # 기본 모델보다 작음

# 4. 시스템 메모리 해제
docker-compose restart backend
```

### Ollama 연결 실패

**증상**: `Warning: Ollama connection failed`

**해결방법**:
```bash
# 1. Ollama 실행 여부 확인
curl http://localhost:11434/api/tags

# 2. Ollama 재시작
docker-compose restart ollama

# 3. 또는 로컬에서 실행
ollama serve

# 4. 모델 다운로드 확인
ollama list
ollama pull mistral
```

### API 서버 시작 오류

**증상**: `ModuleNotFoundError` 또는 `ImportError`

**해결방법**:
```bash
# 1. 의존성 재설치
cd backend
pip install --upgrade -r requirements.txt

# 2. 캐시 삭제 후 재설치
pip cache purge
pip install -r requirements.txt

# 3. 호환성 확인
python -c "import torch; print(torch.__version__)"
python -c "import diffusers; print(diffusers.__version__)"
```

### 이미지 생성 실패

**증상**: `404 Model not found`

**해결방법**:
```bash
# 1. 모델 수동 다운로드
cd backend
python -c "
from diffusers import StableDiffusionPipeline
pipe = StableDiffusionPipeline.from_pretrained('stabilityai/stable-diffusion-2-1')
print('Model loaded successfully')
"

# 2. 또는 더 작은 모델 사용
# requirements.txt에서 모델 변경:
# stabilityai/stable-diffusion-2-1-base
```

### 브라우저에서 이미지가 안 보임

**증상**: Streamlit에서 "이미지를 불러올 수 없습니다"

**해결방법**:
```bash
# 1. API 응답 확인
curl http://localhost:8000/health

# 2. 파일 경로 확인
ls -la data/outputs/

# 3. 로그 확인
docker-compose logs backend
```

### Docker 컨테이너가 시작되지 않음

**증상**: `docker-compose up` 후 모두 종료됨

**해결방법**:
```bash
# 1. 로그 확인
docker-compose logs

# 2. 개별 서비스 확인
docker-compose logs ollama
docker-compose logs backend
docker-compose logs frontend

# 3. 포트 충돌 확인
lsof -i :8000  # Linux/macOS
netstat -an | findstr 8000  # Windows

# 4. 리셋 후 재시작
docker-compose down -v
docker-compose up

# 5. 이미지 재빌드
docker-compose up --build
```

---

## 성능 최적화

### 컴퓨팅 성능

| 설정 | 시간 | VRAM |
|------|------|------|
| RTX 4090 + 50 steps | 1-2분 | 22GB |
| RTX 3090 + 50 steps | 2-3분 | 20GB |
| RTX 3080 + 50 steps | 3-4분 | 10GB |
| RTX 3080 + 20 steps | 1-2분 | 9GB |
| CPU i9-12900K | 10-15분 | RAM 16GB |

### 메모리 최적화 팁

```python
# backend/image_service.py에서 수정

# 1. Attention Slicing 활성화
self.pipe.enable_attention_slicing()

# 2. 순차 CPU 오프로드
self.pipe.enable_sequential_cpu_offload()

# 3. VAE Tiling
from diffusers import StableDiffusionPipeline
pipe.vae.enable_tiling()

# 4. 모델 프루닝
# lighter models:
# - stabilityai/stable-diffusion-2-1-base
# - runwayml/stable-diffusion-v1-5
```

### 속도 최적화

```bash
# 1. 스텝 수 줄이기 (Streamlit에서 가능)
# 기본: 50 → 권장: 20-30

# 2. 더 작은 모델 사용
# requirements.txt 변경

# 3. FP16 정밀도 사용
# backend/image_service.py 수정:
# torch_dtype=torch.float16

# 4. XFormers 설치 (선택)
pip install xformers
# image_service.py에서:
# pipe.enable_xformers_memory_efficient_attention()
```

---

## 다음 단계

1. **nuscenes 데이터셋 통합**
   - 공식 нuscenes mini 데이터셋 다운로드
   - 경로 설정: `backend/nuscenes_utils.py`

2. **고급 변환 구성**
   - `data/transform_templates.json` 커스터마이징
   - 도메인 특화 프롬프트 추가

3. **RAG 시스템 활성화**
   - Qdrant에서 변환 사례 저장
   - 유사 변환 자동 추천

4. **프로덕션 배포**
   - Kubernetes 설정
   - API 인증 추가
   - 모니터링 설정

---

## 유용한 링크

- [Ollama 문서](https://ollama.ai)
- [Hugging Face Diffusers](https://huggingface.co/docs/diffusers)
- [FastAPI 튜토리얼](https://fastapi.tiangolo.com)
- [Streamlit 문서](https://docs.streamlit.io)
- [Qdrant 문서](https://qdrant.tech/documentation)
- [NuScenes 데이터셋](https://www.nuscenes.org)

---

**질문이나 제안이 있으신가요? GitHub Issues에 남겨주세요!**
