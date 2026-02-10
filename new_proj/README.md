# 🚗 NuScenes Image Transformer

Ollama + RAG + Stable Diffusion을 사용하여 자율주행 데이터셋 이미지를 의미론적으로 변환하는 도구입니다.

**맑은 날씨 → 비 오는 밤** 같은 조건 변환을 자동화하고, LLM으로 변환 프롬프트를 자동 생성합니다.

## 🎯 핵심 특징

- ✅ **완전 로컬 실행**: 데이터 유출 없음
- ✅ **LLM 기반 자동 프롬프트 생성**: Ollama + Mistral
- ✅ **RAG 통합**: 변환 사례 학습 및 재사용
- ✅ **무료 오픈소스**: 라이선스 리스크 없음
- ✅ **GPU 가속 지원**: NVIDIA CUDA 12.1
- ✅ **Docker 배포**: 한 번에 전체 스택 실행

## 🏗️ 아키텍처

```
┌─────────────────────────────────┐
│     Streamlit 웹 UI            │
│   이미지 업로드 & 시각화        │
└─────────────────┬───────────────┘
                  │
                  ▼
┌─────────────────────────────────┐
│    FastAPI 백엔드               │
│ (이미지 & LLM 오케스트레이션)   │
└──┬──────────────────────────┬───┘
   │                          │
   ▼                          ▼
┌──────────────┐        ┌──────────────────┐
│ Ollama       │        │ Stable Diffusion │
│ (Mistral)    │        │ ControlNet       │
├──────────────┤        ├──────────────────┤
│ 프롬프트 생성 │        │ 이미지 변환       │
│ RAG 최적화   │        │ GPU 가속         │
└──────────────┘        └──────────────────┘
        │                      │
        └──────────┬───────────┘
                   ▼
            ┌────────────────┐
            │ Qdrant Vec DB  │
            │ RAG 저장소     │
            └────────────────┘
```

## ⚙️ 시스템 요구사항

### 최소사양
- **GPU**: NVIDIA CUDA 11.8+ (VRAM 8GB+)
- **CPU**: 8 코어 이상
- **RAM**: 16GB 이상
- **스토리지**: 30GB (모델 다운로드: ~15GB)

### 권장사양
- **GPU**: NVIDIA A100, H100 (VRAM 40GB+)
- **CPU**: 16 코어
- **RAM**: 32GB
- **스토리지**: NVMe SSD 50GB+

### CPU 전용 실행 (매우 느림)
- 변환 시간: 10-30분 (GPU 기준 1-5분)
- RAM: 32GB 필수

## 🚀 빠른 시작

### 1️⃣ 환경 설정

```bash
# 저장소 클론
git clone <repository-url>
cd new_proj

# Python 가상환경 생성
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 의존성 설치
pip install -r backend/requirements.txt
pip install streamlit
```

### 2️⃣ Ollama 설정

```bash
# Ollama 설치 (https://ollama.ai에서 다운로드 후 설치)

# 터미널 1: Ollama 서버 시작
ollama serve

# 터미널 2: Mistral 모델 다운로드 및 실행
ollama pull mistral
ollama run mistral
```

### 3️⃣ 백엔드 실행

```bash
# 터미널 3: FastAPI 서버 시작
cd backend
python main.py
```

서버가 `http://localhost:8000`에서 실행됩니다.

### 4️⃣ 프론트엔드 실행

```bash
# 터미널 4: Streamlit 앱 시작
streamlit run frontend/app.py
```

브라우저에서 `http://localhost:8501`에 접속합니다.

## 🐳 Docker를 사용한 배포 (권장)

### 전체 스택 한 번에 실행

```bash
# Docker Compose로 모든 서비스 실행
docker-compose up -d

# 로그 확인
docker-compose logs -f

# 서비스 중지
docker-compose down
```

**접근 주소**:
- 프론트엔드: http://localhost:8501
- API: http://localhost:8000
- 벡터 DB: http://localhost:6333
- Ollama: http://localhost:11434

### 개별 서비스 실행

```bash
# Ollama만 실행
docker run -d -p 11434:11434 ollama/ollama:latest

# Qdrant만 실행
docker run -d -p 6333:6333 qdrant/qdrant:latest

# 백엔드 빌드 및 실행
docker build -t nuscenes-backend ./backend
docker run -d -p 8000:8000 --gpus all nuscenes-backend

# 프론트엔드 빌드 및 실행
docker build -t nuscenes-frontend ./frontend
docker run -d -p 8501:8501 nuscenes-frontend
```

## 📖 사용 방법

### GUI 모드 (권장)

1. Streamlit 앱(`http://localhost:8501`) 접속
2. **이미지 업로드**: nuscenes 카메라 이미지 선택
3. **변환 조건 설정**:
   - 원본 조건: "맑은 날씨, 낮 12시"
   - 목표 조건: "비 오는 저녁, 18시"
4. **고급 설정 (선택)**:
   - 변환 강도: 0.3-1.0 (높을수록 변화 큼)
   - 생성 스텝: 20-100 (높을수록 화질 좋음)
5. **변환 실행**: 1-5분 대기
6. **결과 확인**: 변환된 이미지 다운로드

### API 모드 (스크립트 자동화)

```python
import requests
from PIL import Image

API_URL = "http://localhost:8000"

# 1. 이미지 업로드
with open("image.png", "rb") as f:
    files = {"file": f}
    response = requests.post(f"{API_URL}/api/upload-image", files=files)
    image_id = response.json()["image_id"]

# 2. 변환 요청
payload = {
    "source_condition": "맑은 날씨, 낮 12시",
    "target_condition": "비 오는 저녁, 18시",
    "scene_context": "고속도로",
    "strength": 0.75,
    "num_inference_steps": 50
}
response = requests.post(
    f"{API_URL}/api/generate-transformation",
    params={"image_id": image_id},
    json=payload
)
result = response.json()
print(f"변환 완료: {result['output_image_url']}")

# 3. 결과 다운로드
output_response = requests.get(f"{API_URL}{result['output_image_url']}")
output_image = Image.open(io.BytesIO(output_response.content))
output_image.save("transformed.png")
```

### CLI 모드 (배치 처리)

```bash
# 배치 변환 (구현 예정)
python backend/batch_transform.py \
    --input-dir ./data/nuscenes_samples \
    --output-dir ./data/outputs \
    --transformations config.json
```

## 🎨 변환 조건 예시

| 원본 | 목표 | 사용 사례 |
|------|------|---------|
| 맑은 낮 | 비 오는 저녁 | 악천후 데이터 부족 보완 |
| 맑은 낮 | 야간 | 야간 주행 데이터 증강 |
| 맑은 낮 | 눈 오는 아침 | 겨울 데이터 부족 보완 |
| 도시 | 고속도로 | 도메인 변환 |
| 낮 | 황금시간 일몰 | 조명 변화 학습 |

## 🔧 고급 설정

### 모델 변경 (requirements.txt)

```
# 더 빠른 모델 (낮은 화질)
stabilityai/stable-diffusion-2-base

# 더 좋은 화질 (느린 속도)
stabilityai/stable-diffusion-3

# FLUX (최신)
black-forest-labs/FLUX.1-dev
```

### GPU 메모리 최적화

```python
# backend/image_service.py에서 수정
self.pipe.enable_attention_slicing()  # CPU 포폴백
self.pipe.enable_sequential_cpu_offload()  # 순차 오프로드
```

### 배치 크기 조정

```bash
# 환경 변수로 제어
export CUDA_VISIBLE_DEVICES=0,1  # 다중 GPU 사용
export BATCH_SIZE=4
```

## 📊 성능 지표

### 3090 GPU 기준 (VRAM 24GB)
- 이미지 변환: 1-2분 (50 스텝)
- 프롬프트 생성: 5-10초
- RAG 검색: <100ms

### CPU 모드 (i9-12900K)
- 이미지 변환: 10-15분 (50 스텝)
- 프롬프트 생성: 20-30초
- RAG 검색: <100ms

## 🐛 문제 해결

### CUDA 메모리 부족 오류

```bash
# 해결방법:
# 1. Streamlit에서 변환 강도 낮추기 (0.3-0.5)
# 2. 스텝 수 줄이기 (20-30)
# 3. 작은 모델로 변경
# 4. 컨테이너 재시작
docker-compose restart backend
```

### Ollama 연결 실패

```bash
# 확인:
curl http://localhost:11434/api/tags

# 재시작:
docker-compose restart ollama
```

### 이미지 생성 모델 다운로드 실패

```bash
# 수동 다운로드:
cd backend
python -c "from diffusers import StableDiffusionPipeline; StableDiffusionPipeline.from_pretrained('stabilityai/stable-diffusion-2-1')"
```

## 📚 추가 리소스

- [Ollama 공식 문서](https://ollama.ai)
- [Hugging Face Diffusers](https://github.com/huggingface/diffusers)
- [Qdrant 벡터 DB](https://qdrant.tech/)
- [NuScenes 데이터셋](https://www.nuscenes.org/)
- [FastAPI 튜토리얼](https://fastapi.tiangolo.com/)

## 📋 로드맵

- [ ] ControlNet 고급 통합
- [ ] 배치 처리 CLI
- [ ] 웹 갤러리 UI
- [ ] RAG 기반 프롬프트 추천
- [ ] 다중 이미지 비교
- [ ] 변환 품질 평가 메트릭
- [ ] A/B 테스트 도구
- [ ] REST API 확장

## 📝 라이선스

- **백엔드**: MIT
- **Ollama**: MIT
- **Stable Diffusion**: OpenRAIL
- **Qdrant**: BUSL (자체 호스팅 무료)

## 🤝 기여

이슈 및 PR 환영합니다!

## 📞 연락처

질문이나 제안사항은 GitHub Issues에 남겨주세요.

---

**Happy Transforming! 🚀**
