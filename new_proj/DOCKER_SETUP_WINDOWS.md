# Windows Docker 설치 & 설정 가이드

## 📋 단계별 체크리스트

- [ ] **1단계**: WSL2 및 Hyper-V 활성화 확인
- [ ] **2단계**: Docker Desktop for Windows 설치
- [ ] **3단계**: NVIDIA GPU 지원 설정
- [ ] **4단계**: 설치 검증
- [ ] **5단계**: 프로젝트 폴더 마운트

---

## 🚀 1단계: WSL2 및 Hyper-V 활성화

Windows Docker는 **WSL2** (Windows Subsystem for Linux 2) 위에서 실행됩니다.

### 1-1: WSL2 설치 여부 확인

**PowerShell (관리자)에서 실행**:
```powershell
# WSL 버전 확인
wsl --list --verbose

# 출력 예:
#   NAME            STATE           VERSION
#   Ubuntu          Running         2
```

**이미 WSL2가 설치되어 있으면 ✅ 다음 단계로 넘어가세요.**

### 1-2: WSL2 설치 (필요한 경우)

**PowerShell (관리자)에서 실행**:
```powershell
# WSL2 자동 설치 (Windows 11)
wsl --install

# 또는 수동 설치 (Windows 10/11)
# 1. 실행 → optionalfeatures.exe 열기
# 2. "Linux용 Windows 하위 시스템" 활성화
# 3. "Virtual Machine Platform" 활성화
# 4. 재부팅 필요
```

### 1-3: Ubuntu Linux 배포판 설치 (필수)

```powershell
# 최신 Ubuntu 설치
wsl --install -d Ubuntu-22.04

# 또는 Microsoft Store에서:
# "Ubuntu 22.04 LTS" 검색 후 설치
```

**설치 후 Ubuntu 터미널 열기**:
```bash
# 처음 실행 시 사용자명, 비밀번호 설정
username: your_username
password: your_password
```

### 1-4: WSL2 성능 최적화

**파일 위치**: `C:\Users\<username>\.wslconfig`

**파일 생성 또는 편집** (메모장):
```ini
[wsl2]
# WSL2에 할당할 메모리 (16GB 권장)
memory=16GB

# 할당할 CPU 코어 수 (8개 권장)
processors=8

# 스왑 메모리 (GB)
swap=4

# 가상 부팅 디스크 크기 (GB)
localhostForwarding=true
```

**설정 적용**:
```powershell
# PowerShell (관리자)에서:
wsl --shutdown
# WSL 재시작 시 새 설정 적용
```

---

## 🐳 2단계: Docker Desktop 설치

### 2-1: Docker Desktop 다운로드

**공식 사이트**: https://www.docker.com/products/docker-desktop

**Windows**: [Docker Desktop for Windows](https://desktop.docker.com/win/main/amd64/Docker%20Desktop%20Installer.exe)

### 2-2: 설치 실행

1. **Docker Desktop Installer.exe** 실행
2. **설치 옵션**:
   - ✅ **WSL2 backend** 선택 (기본값)
   - ✅ **Add Docker to PATH** 선택
3. **설치** 클릭
4. **재부팅** 필수

### 2-3: 설치 확인

```powershell
# PowerShell에서 실행
docker --version
# 출력: Docker version 25.0.0, build xyz

docker-compose --version
# 출력: Docker Compose version 2.x.x
```

---

## 🎮 3단계: NVIDIA GPU 지원 설정 (매우 중요)

GPU 가속을 사용하지 않으면 변환이 **10배 느려집니다** ⚠️

### 3-1: NVIDIA 드라이버 확인

```powershell
# GPU 확인
nvidia-smi

# 출력 예:
# NVIDIA-SMI 550.100
# Driver Version: 550.100
# CUDA Version: 12.1
```

**NVIDIA 드라이버 미설치 시**:
- https://www.nvidia.com/Download/driverDetails.aspx 에서 다운로드
- 본인의 GPU 모델 선택 후 설치

### 3-2: NVIDIA Container Runtime 설치

**PowerShell (관리자)에서 실행**:
```powershell
# NVIDIA GPU 지원 설치
# Windows 버전에 따라 다르므로 공식 문서 참고:
# https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html

# 또는 WSL2 Ubuntu 터미널에서:
sudo apt-get update
sudo apt-get install -y nvidia-docker2
sudo usermod -aG docker $USER
sudo systemctl restart docker
```

### 3-3: Docker Desktop GPU 활성화

**Docker Desktop 설정 (GUI)**:
1. Docker Desktop 아이콘 → **Settings**
2. **Resources** → **Advanced**
3. **GPU CUDA 39.2** 토글 **ON**
4. **Apply & Restart**

### 3-4: GPU 지원 테스트

```powershell
# GPU가 Docker에서 보이는지 확인
docker run --rm --gpus all nvidia/cuda:12.1.1-runtime-ubuntu22.04 nvidia-smi

# 출력 예:
# NVIDIA GPU 정보가 표시되면 ✅ 성공
```

**문제 발생 시**:
```powershell
# WSL2에서 직접 테스트
wsl -d Ubuntu-22.04 nvidia-smi

# GPU가 보이지 않으면:
# 1. NVIDIA 드라이버 업데이트
# 2. WSL2 커널 업데이트:
wsl --update
wsl --shutdown
# 그 후 재시작
```

---

## ✅ 4단계: 설치 검증

```powershell
# PowerShell에서 각 명령어 실행

# 1. Docker 설치 확인
docker --version

# 2. Docker Compose 설치 확인
docker-compose --version

# 3. WSL2 백엔드 확인
docker info | Select-String "OS/Arch", "Kernel"

# 4. GPU 지원 확인 (옵션)
docker run --rm --gpus all ubuntu nvidia-smi
```

**예상 출력**:
```
Docker version 25.0.0
Docker Compose version 2.x.x
OS/Arch: linux/x86_64
Kernel: 5.15.x
```

---

## 🔧 5단계: 프로젝트 폴더 마운트 최적화

### 문제: Windows ↔ WSL2 성능 저하

Windows 네이티브 폴더 (`C:\Users\...`)에서 Docker 실행 시 **I/O 성능 50% 저하**

### 해결책 A: WSL2 내부에서 개발 (권장)

```powershell
# PowerShell에서:
wsl -d Ubuntu-22.04

# Ubuntu 터미널에서:
cd ~
mkdir projects
cd projects
git clone <your-repo-url>
cd new_proj
```

### 해결책 B: Windows 폴더 사용 (현재 상태)

**docker-compose.yml 최적화**:
```yaml
# 기존
volumes:
  - ./backend:/workspace/backend

# 개선됨 (WSL2 캐싱 활성화)
volumes:
  - ./backend:/workspace/backend:cached
  - ./data:/workspace/data:delegated
  
# delegated: 컨테이너 → 호스트 쓰기 지연
# cached: 호스트 → 컨테이너 읽기 지연
```

---

## 🎯 최종 검증: 간단한 Docker 실행

```powershell
# 1. Docker 이미지 다운로드 (약 1GB, 2-5분)
docker pull ubuntu:22.04

# 2. 컨테이너 실행 테스트
docker run --rm ubuntu:22.04 echo "Docker is working!"

# 출력:
# Docker is working!

# 3. (GPU 있으면) CUDA 테스트
docker run --rm --gpus all nvidia/cuda:12.1.1-runtime-ubuntu22.04 nvidia-smi
```

---

## ⚠️ 일반적인 문제 및 해결

### 문제 1: "Docker daemon is not running"

```powershell
# Docker Desktop 시작
# 1. 버튼 검색 → Docker → 실행
# 또는
# 2. PowerShell에서:
Start-Process 'C:\Program Files\Docker\Docker\Docker.exe'

# 3. 대기 (약 1분)
docker ps
```

### 문제 2: "The container name is already in use"

```powershell
# 기존 컨테이너 제거
docker-compose down

# 또는 전체 정리
docker-compose down -v
```

### 문제 3: "Cannot connect to the Docker daemon"

```powershell
# WSL2 재설정
wsl --shutdown

# Docker Desktop 재시작
# 또는
Restart-Service docker

# 5초 대기 후
docker ps
```

### 문제 4: GPU가 Docker에서 안 보임

```powershell
# 1. NVIDIA 드라이버 확인
nvidia-smi

# 2. WSL2 커널 업데이트
wsl --update
wsl --shutdown

# 3. Docker Desktop 재시작
# 설정 → Resources → Advanced → GPU CUDA 스위치 확인

# 4. WSL2에서 직접 테스트
wsl -d Ubuntu-22.04 nvidia-smi
```

---

## 🚀 다음: 프로젝트 실행 준비

Docker 설치 완료 후:

```powershell
# 프로젝트 디렉토리로 이동
cd c:\Users\dkqhz\Desktop\new_proj

# Docker 이미지 빌드 (첫 실행만, 5-10분)
docker-compose build

# 모든 서비스 시작 (약 1분)
docker-compose up

# 또는 백그라운드 실행
docker-compose up -d

# 상태 확인
docker-compose ps

# 로그 확인
docker-compose logs -f
```

---

## 📊 Docker 리소스 할당 최적화

**Docker Desktop Settings** → **Resources**:
- **CPUs**: 8개 (또는 전체의 75%)
- **Memory**: 16GB (또는 전체의 75%)
- **Swap**: 2GB
- **Disk Image**: 100GB

---

## 💾 디스크 공간 확보

모델 다운로드 시 약 **15-20GB** 필요:

```powershell
# Docker 이미지/컨테이너 크기 확인
docker system df

# 불필요한 이미지 제거
docker image prune -a

# 전체 정리 (주의: 모든 컨테이너 삭제)
docker system prune -a
```

---

**✅ Docker 설치 완료 후 다음 단계: nuscenes 데이터셋 다운로드!**
