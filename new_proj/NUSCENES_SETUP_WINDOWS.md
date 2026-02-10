# NuScenes 데이터셋 설정 가이드 (Windows)

## 📋 단계별 체크리스트

- [ ] nuscenes 계정 등록
- [ ] nuscenes mini 데이터셋 다운로드
- [ ] 프로젝트 경로 설정
- [ ] 데이터 검증

---

## 1️⃣ NuScenes 공식 데이터셋 다운로드

### 1-1: 계정 등록

1. **NuScenes 공식 사이트**: https://www.nuscenes.org/
2. **"Download" 버튼** 클릭
3. **"Register"** 또는 **"Sign In"**
4. 이메일/비밀번호로 계정 생성

### 1-2: Mini 데이터셋 다운로드

**nuscenes-mini 권장 이유**:
- 크기: ~2-3GB (작음)
- 샘플: 8개 scene, 406 frames
- 프로토타이핑용 충분
- 다운로드 시간: 10-30분

**다운로드 링크** (로그인 필수):
```
https://www.nuscenes.org/nuscenes (Dataset 탭)
```

**선택 사항**:
1. **nuscenes-mini.tar.gz** ~3GB (권장)
2. **v1.0-mini** (메타데이터만) ~500MB

---

## 2️⃣ 로컬 설정 (소규모 테스트용)

### 옵션 A: 공식 데이터셋 직접 다운로드

#### Step 1: 다운로드 폴더 생성

```powershell
# PowerShell에서
mkdir c:\Users\dkqhz\Desktop\new_proj\data\nuscenes
cd c:\Users\dkqhz\Desktop\new_proj\data\nuscenes

# 디렉토리 구조
# data/nuscenes/
# ├── v1.0-mini/           (메타데이터)
# ├── samples/             (카메라 이미지)
# ├── sweeps/              (라이더 스캔)
# └── expanding/           (그 외 센서 데이터)
```

#### Step 2: 아카이브 추출

```powershell
# nuscenes-mini.tar.gz를 다운로드한 경우
# Windows 10/11에서 tar 지원:

tar -xzf nuscenes-mini.tar.gz -C c:\Users\dkqhz\Desktop\new_proj\data\nuscenes

# 또는 7-Zip 사용:
# 1. https://www.7-zip.org/ 설치
# 2. 파일 우클릭 → 7-Zip → 항목 추출
```

#### Step 3: 경로 확인

```powershell
# 올바른 구조 확인
dir c:\Users\dkqhz\Desktop\new_proj\data\nuscenes

# 출력 예:
# v1.0-mini/
# samples/
# sweeps/
```

### 옵션 B: 파이썬 스크립트로 샘플 생성 (빠른 테스트)

nuscenes 없이 테스트하려면, 더미 이미지를 생성하는 스크립트를 사용:

```powershell
# 프로젝트 디렉토리에서
python create_sample_data.py
```

[create_sample_data.py 파일은 아래 참조]

---

## 3️⃣ Docker 환경에서 마운트

### docker-compose.yml 설정

```yaml
services:
  backend:
    volumes:
      - ./data/nuscenes:/workspace/data/nuscenes:ro  # 읽기 전용
      - ./data/outputs:/workspace/data/outputs
```

---

## 4️⃣ nuscenes 파이썬 라이브러리 (옵션)

nuscenes 데이터셋을 프로그래밍으로 다루려면:

```bash
# 설치
pip install nuscenes

# image_loader.py에서 사용
from nuscenes.nuscenes import NuScenes
nusc = NuScenes(version='v1.0-mini', dataroot='./data/nuscenes')
```

requirements.txt에 추가:
```
nuscenes-devkit==1.1.10
```

---

## 5️⃣ 샘플 이미지로 빠르게 테스트

### 옵션 A: 간단한 테스트 이미지 생성

**create_sample_data.py** 생성:

```python
import os
from PIL import Image
import numpy as np
from pathlib import Path

def create_sample_nuscenes_data():
    """테스트용 샘플 이미지 생성"""
    
    sample_dir = Path("./data/nuscenes/samples")
    cameras = ["CAM_FRONT", "CAM_FRONT_RIGHT", "CAM_BACK_RIGHT", 
               "CAM_BACK", "CAM_BACK_LEFT", "CAM_FRONT_LEFT"]
    
    for camera in cameras:
        camera_dir = sample_dir / camera
        camera_dir.mkdir(parents=True, exist_ok=True)
        
        # 512x512 더미 이미지 생성
        for i in range(3):
            img = Image.new('RGB', (512, 512), 
                           color=(np.random.randint(0, 255),
                                  np.random.randint(0, 255),
                                  np.random.randint(0, 255)))
            img.save(camera_dir / f"sample_{i:04d}.jpg")
            print(f"Created: {camera}/sample_{i:04d}.jpg")
    
    print(f"\n✓ {len(cameras)} 카메라별 샘플 이미지 생성 완료")
    print(f"경로: {sample_dir}")

if __name__ == "__main__":
    create_sample_nuscenes_data()
```

실행:
```powershell
python create_sample_data.py
```

### 옵션 B: 실제 nuscenes mini 데이터셋 사용 (권장)

1. https://www.nuscenes.org/download 에서 다운로드
2. `c:\Users\dkqhz\Desktop\new_proj\data\nuscenes\` 에 추출

---

## 6️⃣ 프로젝트 코드에서 사용

### nuscenes_utils.py 활용

```python
from backend.nuscenes_utils import NuscenesLoader, ConditionMapper

# 1. nuscenes 로더 초기화
loader = NuscenesLoader(nuscenes_root="./data/nuscenes")

# 2. 사용 가능한 샘플 확인
samples = loader.list_samples(limit=10)
print(f"Available samples: {len(samples)}")

for sample_name, image_path in samples[:3]:
    print(f"  {sample_name}: {image_path}")

# 3. 변환 조건 파싱
condition = ConditionMapper.parse_condition("맑은 날씨, 낮 12시")
print(f"Parsed condition: {condition}")

# 4. 변환 템플릿 제안
template = ConditionMapper.get_template("clear_to_rain")
print(f"Template: {template['prompt']}")
```

---

## 7️⃣ 데이터 검증

### 데이터 확인 스크립트

```python
# validate_nuscenes.py
from pathlib import Path

def validate_nuscenes_data(root_path="./data/nuscenes"):
    """nuscenes 데이터 구조 검증"""
    root = Path(root_path)
    
    # 필수 디렉토리
    required_dirs = ["samples", "sweeps", "v1.0-mini"]
    
    print("Validating nuscenes data structure...")
    print(f"Root: {root}\n")
    
    for dir_name in required_dirs:
        dir_path = root / dir_name
        if dir_path.exists():
            # 하위 파일 개수
            if dir_name == "samples":
                cameras = list(dir_path.glob("CAM_*"))
                total_images = sum(len(list(c.glob("*.jpg"))) for c in cameras)
                print(f"✓ {dir_name}/")
                print(f"    Cameras: {len(cameras)}")
                print(f"    Total images: {total_images}")
            else:
                files = list(dir_path.glob("*"))
                print(f"✓ {dir_name}/ ({len(files)} items)")
        else:
            print(f"✗ {dir_name}/ NOT FOUND")
    
    # 샘플 이미지 확인
    print("\nSample images:")
    samples_dir = root / "samples"
    if samples_dir.exists():
        for camera in list(samples_dir.glob("CAM_*"))[:2]:
            images = list(camera.glob("*.jpg"))
            if images:
                print(f"  {camera.name}: {len(images)} images")
                print(f"    Preview: {images[0].name}")

if __name__ == "__main__":
    validate_nuscenes_data()
```

실행:
```powershell
python validate_nuscenes.py
```

---

## 8️⃣ 빠른 테스트 명령어

### nuscenes 데이터 없이 테스트

```bash
# API 헬스 체크
curl http://localhost:8000/health

# 테스트 이미지로 변환 (자동 생성됨)
python test_quick.py
```

### 실제 nuscenes 이미지로 테스트

```python
# test_with_nuscenes.py
import requests
from pathlib import Path

def test_with_nuscenes():
    """실제 nuscenes 이미지로 테스트"""
    
    # 첫 번째 nuscenes 이미지 찾기
    nuscenes_path = Path("./data/nuscenes/samples")
    
    for camera_dir in nuscenes_path.glob("CAM_*"):
        images = list(camera_dir.glob("*.jpg"))
        if images:
            image_path = images[0]
            print(f"Testing with: {image_path}")
            
            # API 호출
            with open(image_path, "rb") as f:
                files = {"file": f}
                response = requests.post(
                    "http://localhost:8000/api/upload-image",
                    files=files
                )
            
            if response.status_code == 200:
                result = response.json()
                print(f"✓ Upload successful: {result['image_id']}")
                return result['image_id']
    
    print("✗ No nuscenes images found")
    return None

if __name__ == "__main__":
    image_id = test_with_nuscenes()
    if image_id:
        print(f"Image ID for transformation: {image_id}")
```

실행:
```powershell
python test_with_nuscenes.py
```

---

## 📊 저장소 구조 (최종)

```
new_proj/
├── data/
│   ├── nuscenes/
│   │   ├── v1.0-mini/           (메타데이터: ~500MB)
│   │   ├── samples/             (카메라 이미지: ~2GB)
│   │   │   ├── CAM_FRONT/
│   │   │   ├── CAM_FRONT_RIGHT/
│   │   │   ├── CAM_BACK/
│   │   │   ├── CAM_BACK_LEFT/
│   │   │   ├── CAM_BACK_RIGHT/
│   │   │   └── CAM_FRONT_LEFT/
│   │   ├── sweeps/              (라이더: 선택)
│   │   └── expanding/           (그 외: 선택)
│   │
│   ├── uploads/                 (업로드 이미지)
│   ├── outputs/                 (변환 결과)
│   └── samples/                 (테스트 이미지)
│
├── backend/
├── frontend/
└── docker-compose.yml
```

---

## ⚠️ 일반적인 문제

### 문제 1: "nuscenes 경로를 찾을 수 없음"

```python
# backend/nuscenes_utils.py 수정
nuscenes_root = "./data/nuscenes"  # 상대경로
# 또는
nuscenes_root = "c:\\Users\\dkqhz\\Desktop\\new_proj\\data\\nuscenes"  # 절대경로
```

### 문제 2: 데이터가 너무 큼 (저장소 부족)

**해결**:
1. nuscenes mini만 사용 (~3GB)
2. 특정 카메라만 사용:
   ```bash
   # CAM_FRONT만 사용
   for /d %d in (samples\*) do (
       if not "%d"=="samples\CAM_FRONT" del /s /q "%d"
   )
   ```

### 문제 3: Docker에서 nuscenes 접근 불가

```yaml
# docker-compose.yml 수정
volumes:
  - ./data/nuscenes:/workspace/data/nuscenes:ro
  # :ro = read-only (안전)
  # 절대경로도 가능:
  # - c:\Users\dkqhz\Desktop\new_proj\data\nuscenes:/workspace/data/nuscenes:ro
```

---

## 💡 최적화 팁

### 1. 배치 처리 (여러 이미지 한 번에)

```bash
# 모든 nuscenes 이미지 변환
python batch_transform.py \
    --input-dir ./data/nuscenes/samples/CAM_FRONT \
    --output-dir ./data/outputs \
    --limit 10
```

### 2. 이미지 전처리

```python
# 모든 이미지를 512x512로 정규화
from PIL import Image
from pathlib import Path

for img_path in Path("./data/nuscenes/samples").rglob("*.jpg"):
    img = Image.open(img_path)
    img_resized = img.resize((512, 512))
    img_resized.save(img_path)
```

### 3. 캐싱 (같은 이미지 반복 처리 방지)

```python
# LRU 캐시 사용
from functools import lru_cache

@lru_cache(maxsize=100)
def load_nuscenes_image(image_id):
    # 이미지 로드 로직
    pass
```

---

**✅ nuscenes 설정 완료 후 다음 단계: 전체 시스템 테스트!**
