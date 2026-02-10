# Windows 완전 설치 가이드 (5단계)

**목표: Windows에서 Docker를 통해 nuscenes 이미지 변환 시스템 구축**  
**총 소요 시간: 1-2시간 (다운로드 시간 제외)**

## 🎯 단계별 체크리스트

- [ ] **1단계**: Docker 설치 & 검증 (30분)
- [ ] **2단계**: nuscenes 데이터셋 준비 (30분 + 다운로드)
- [ ] **3단계**: Ollama 설치 (10분)
- [ ] **4단계**: 프로젝트 빌드 (5-10분)
- [ ] **5단계**: 시스템 테스트 (10분)

---

## 📌 1단계: Docker 설치 & 검증 (30분)

### 1-1️⃣ 빠른 체크리스트

```powershell
# PowerShell (관리자)에서 다음 명령 실행

# WSL2 확인
wsl --list --verbose

# Docker 설치 확인
docker --version
docker-compose --version

# GPU 확인
nvidia-smi
```

**모두 OK면 ✅ 1-3으로 건너뛰세요**

### 1-2️⃣ 설치 필요한 경우

**상세 가이드**: [DOCKER_SETUP_WINDOWS.md](DOCKER_SETUP_WINDOWS.md) 참고

**빠른 요약**:
1. **WSL2 활성화**:
   ```powershell
   # PowerShell (관리자)
   wsl --install
   wsl --install -d Ubuntu-22.04
   ```

2. **Docker Desktop 설치**:
   - https://www.docker.com/products/docker-desktop 다운로드
   - 설치 시 **WSL2 backend** 선택
   - 재부팅 필수

3. **NVIDIA GPU 지원 (선택)**: [DOCKER_SETUP_WINDOWS.md 3단계](DOCKER_SETUP_WINDOWS.md#3%EF%B8%8F%E2%9B%94-%EB%8B%A8%EA%B3%84-nvidia-gpu-%EC%A7%80%EC%9B%90-%EB%B0%94%EB%A7%A4%EC%9A%B0%EB%A4%B4-%EB%A7%A4%EC%9A%B0-%EC%A4%91%EC%9A%94) 참고

### 1-3️⃣ 설치 검증

```powershell
# 프로젝트 디렉토리에서
cd c:\Users\dkqhz\Desktop\new_proj

# 자동 검증 스크립트 실행
powershell -File check_docker_setup.ps1

# 또는 일반 방법
docker ps
docker-compose --version
```

**출력**:
```
docker ps
CONTAINER ID   IMAGE     COMMAND   CREATED   STATUS   PORTS     NAMES
(컨테이너가 없어도 OK)

docker-compose --version
Docker Compose version 2.x.x
```

---

## 🎯 2단계: nuscenes 데이터셋 준비 (선택사항, 권장)

### 2-1️⃣ 빠른 선택

**A. 테스트 이미지로 빠르게 시작** (권장, 5분):
```powershell
cd c:\Users\dkqhz\Desktop\new_proj

# 샘플 이미지 생성
python create_sample_data.py
```

**B. 실제 nuscenes 데이터셋 사용** (1-2시간, 더 현실적):

### 2-2️⃣ nuscenes 데이터셋 다운로드

1. **계정 가입**: https://www.nuscenes.org/
2. **nuscenes-mini 다운로드** (3GB)
3. 다운로드 후 압축 해제:
   ```powershell
   # PowerShell
   mkdir c:\Users\dkqhz\Desktop\new_proj\data\nuscenes
   cd c:\Users\dkqhz\Desktop\new_proj\data\nuscenes
   
   # tar 또는 7-zip으로 압축 해제
   tar -xzf <다운로드_경로>\nuscenes-mini.tar.gz
   ```

**상세 가이드**: [NUSCENES_SETUP_WINDOWS.md](NUSCENES_SETUP_WINDOWS.md)

---

## 🎯 3단계: Ollama 설치 (10분)

### 3-1️⃣ Ollama 다운로드 & 설치

1. **공식 사이트**: https://ollama.ai/
2. **"Download"** 클릭 → Windows 버전 선택
3. **OllamaSetup.exe** 실행
4. 설치 완료 후 재부팅 (선택)

### 3-2️⃣ Ollama 모델 다운로드

```powershell
# PowerShell에서

# Ollama 서버 시작
ollama serve

# (다른 PowerShell에서) 모델 다운로드
ollama pull mistral
# 약 4GB, 5-10분 소요

# (옵션) 임베딩 모델도 다운로드
ollama pull nomic-embed-text
```

### 3-3️⃣ Ollama 확인

```powershell
# Ollama 실행 중일 때
curl http://localhost:11434/api/tags

# 출력: mistral 모델이 있으면 OK
```

---

## 🎯 4단계: 프로젝트 빌드 & 실행 (15-20분)

### 4-1️⃣ 모든 서비스 시작 (Docker)

```powershell
# 프로젝트 디렉토리
cd c:\Users\dkqhz\Desktop\new_proj

# 이미지 빌드 (첫 실행만, 5-10분)
docker-compose build

# 서비스 시작
docker-compose up -d

# 상태 확인
docker-compose ps

# 로그 보기
docker-compose logs -f backend
```

**예상 출력**:
```
SERVICE           STATUS
ollama            Up (healthy)
qdrant            Up (healthy)
backend           Up (running)
frontend          Up (running)
```

### 4-2️⃣ 또는 로컬에서 직접 실행 (더 빨면서도 따라하기 어려움)

```powershell
# 터미널 1: Ollama (이미 실행 중이면 OK)
ollama serve

# 터미널 2: FastAPI 백엔드
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python main.py

# 터미널 3: Streamlit 프론트엔드
pip install streamlit
streamlit run frontend/app.py
```

---

## 🎯 5단계: 시스템 테스트 & 사용 (10분)

### 5-1️⃣ 자동 테스트

```powershell
cd c:\Users\dkqhz\Desktop\new_proj

# 빠른 테스트 실행
python test_quick.py
```

**예상 결과**:
```
✓ API 서버 연결됨
✓ 업로드 성공 (ID: abc12345)
✓ 변환 완료
✓ 모든 엔드포인트 테스트 완료
```

### 5-2️⃣ 웹 UI에서 사용

1. **브라우저 열기**: http://localhost:8501
2. **이미지 업로드**: 테스트 이미지 선택
3. **변환 조건 설정**:
   - 원본: "맑은 날씨, 낮 12시"
   - 목표: "비 오는 저녁, 18시"
4. **고급 설정** (선택):
   - 변환 강도: 0.75
   - 스텝: 30-50 (처음엔 낮게)
5. **변환 실행**: 1-5분 대기
6. **결과 다운로드**

### 5-3️⃣ API로 직접 사용 (자동화)

```powershell
# PowerShell에서 API 테스트

# 1. 헬스 체크
curl http://localhost:8000/health

# 2. 설정 확인
curl http://localhost:8000/api/config

# 3. 이미지 조회
curl http://localhost:8000/api/transformations
```

---

## 🔍 상태 확인

### 각 서비스 접근 주소

| 서비스 | URL | 설명 |
|--------|-----|------|
| **Streamlit UI** | http://localhost:8501 | 웹 인터페이스 |
| **FastAPI** | http://localhost:8000 | REST API |
| **API Docs** | http://localhost:8000/docs | Swagger 문서 |
| **Ollama** | http://localhost:11434 | LLM 서버 |
| **Qdrant** | http://localhost:6333 | 벡터 DB |

### 서비스 상태 확인 명령어

```powershell
# Docker 상태
docker-compose ps

# 로그 보기
docker-compose logs -f               # 모든 서비스
docker-compose logs -f backend       # 백엔드만
docker-compose logs -f frontend      # 프론트엔드만

# 특정 컨테이너 접속
docker exec -it nuscenes-backend bash

# 컨테이너 리소스 사용량
docker stats
```

---

## ⚠️ 일반적인 문제 & 해결

### "Docker daemon is not running"

```powershell
# Docker Desktop 시작
Start-Process "C:\Program Files\Docker\Docker\Docker.exe"

# 또는 검색에서 Docker 실행
```

### "Port 8000/8501 already in use"

```powershell
# 포트 사용 중인 프로세스 찾기
netstat -ano | findstr "8000"

# 프로세스 종료
taskkill /PID <PID> /F

# 또는 완전 리셋
docker-compose down -v
docker-compose up -d
```

### "GPU not available in Docker"

1. **nvidia-smi 확인**:
   ```powershell
   nvidia-smi
   ```

2. **Docker Desktop GPU 활성화**:
   - Settings → Resources → Advanced → GPU CUDA 토글 ON

3. **WSL2 커널 업데이트**:
   ```powershell
   wsl --update
   wsl --shutdown
   ```

### "Out of memory" 오류

**원인**: GPU VRAM 부족

**해결**:
1. Streamlit에서 변환 강도 낮추기 (0.3-0.5)
2. 스텝 수 줄이기 (20-30)
3. 더 작은 모델로 변경 (requirements.txt)
4. 컨테이너 재시작:
   ```powershell
   docker-compose restart backend
   ```

### "Ollama connection failed"

```powershell
# Ollama 실행 확인
curl http://localhost:11434/api/tags

# 실행 중 아니면
ollama serve

# 또는 Docker에서 실행:
docker-compose restart ollama
```

---

## 📊 GPU 최적화 설정

현재 GPU에 맞는 최적화 자동 적용됩니다.

### GPU 메모리별 예상 성능

| GPU | VRAM | 예상 시간 | 설정 |
|-----|------|---------|------|
| RTX 4090 | 24GB | 1-2분 | aggressive |
| RTX 3090 | 24GB | 2-3분 | normal |
| RTX 3080 | 10GB | 3-4분 | balanced |
| RTX 3080 | 10GB | 1-2분* | balanced (20 steps) |
| RTX 3060 | 12GB | 4-5분 | balanced |
| CPU i9 | - | 10-15분 | cpu |

**GPU 메모리 부족 시**:
```bash
# 환경 변수 설정 (docker-compose.yml)
environment:
  - GPU_PROFILE=minimal
```

---

## 🚀 다음 단계

### 즉시 할 수 있는 것
1. ✅ nuscenes 이미지로 테스트
2. ✅ 변환 조건 커스터마이징
3. ✅ 배치 변환 자동화

### 향후 추가 기능
- [ ] ControlNet 통합 (구조 보존)
- [ ] RAG 기반 프롬프트 추천
- [ ] 변환 품질 평가 메트릭
- [ ] 웹 갤러리

### 프로덕션 배포
- [ ] API 인증 추가
- [ ] 사용자 관리
- [ ] 모니터링 대시보드

---

## 📚 상세 가이드

- [Docker 설정](DOCKER_SETUP_WINDOWS.md)
- [nuscenes 데이터셋](NUSCENES_SETUP_WINDOWS.md)
- [API 문서](README.md#-api-엔드포인트)
- [빠른 시작](QUICKSTART.md)

---

## 💡 팁

### 개발 중 빠른 재시작

```powershell
# 전체 재시작
docker-compose down
docker-compose up -d

# 특정 서비스만 재시작
docker-compose restart backend

# 새로운 코드 적용
docker-compose build --no-cache
docker-compose up -d
```

### 로그 추적

```powershell
# 실시간 로그
docker-compose logs -f backend

# 최근 100줄
docker-compose logs --tail=100 backend

# 특정 시간대
docker-compose logs --since 10m backend
```

### 성능 모니터링

```powershell
# Docker 리소스 사용량
docker stats

# GPU 모니터링 (WSL2에서)
wsl -d Ubuntu-22.04 nvidia-smi -l 1
```

---

**✅ 모든 설정 완료되었습니다! 이제 시스템을 즐겨보세요! 🎉**
