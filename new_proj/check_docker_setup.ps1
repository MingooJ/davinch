# Windows Docker 설치 상태 확인 스크립트 (PowerShell)
# 관리자 권한 필수
# 실행: powershell -File check_docker_setup.ps1

Write-Host ""
Write-Host "===============================================" -ForegroundColor Cyan
Write-Host "  Windows Docker 설치 상태 확인" -ForegroundColor Cyan
Write-Host "===============================================" -ForegroundColor Cyan
Write-Host ""

# 함수 정의
function CheckCommand {
    param(
        [string]$Name,
        [string]$Command,
        [string]$ErrorMessage
    )
    
    Write-Host "[CHECK] $Name..." -ForegroundColor Yellow
    
    try {
        $output = & $command 2>$null
        Write-Host "  ✓ $Name 설치됨" -ForegroundColor Green
        if ($output) {
            Write-Host "  $($output | Select-Object -First 1)"
        }
        return $true
    }
    catch {
        Write-Host "  ✗ $Name 미설치" -ForegroundColor Red
        Write-Host "  해결: $ErrorMessage" -ForegroundColor Gray
        return $false
    }
}

$allPass = $true

# 1. WSL2 확인
Write-Host "[1] WSL2 설치 상태 확인..." -ForegroundColor Cyan
try {
    $wslOutput = wsl --list --verbose 2>$null
    if ($wslOutput) {
        Write-Host "  ✓ WSL2 설치됨" -ForegroundColor Green
        Write-Host ($wslOutput | Select-Object -First 3)
    }
} catch {
    Write-Host "  ✗ WSL2 미설치" -ForegroundColor Red
    Write-Host "  해결: DOCKER_SETUP_WINDOWS.md 의 1단계 참고" -ForegroundColor Gray
    $allPass = $false
}
Write-Host ""

# 2. Docker 확인
if (-not (CheckCommand -Name "Docker" -Command "docker --version" -ErrorMessage "DOCKER_SETUP_WINDOWS.md 참고")) {
    $allPass = $false
    Write-Host ""
    exit 1
}
Write-Host ""

# 3. Docker Compose 확인
CheckCommand -Name "Docker Compose" -Command "docker-compose --version" -ErrorMessage "Docker Desktop 재설치" | Out-Null
Write-Host ""

# 4. Docker 데몬 확인
Write-Host "[4] Docker 데몬 실행 상태 확인..." -ForegroundColor Cyan
try {
    $dockerPs = docker ps 2>$null
    Write-Host "  ✓ Docker 데몬 실행 중" -ForegroundColor Green
} catch {
    Write-Host "  ✗ Docker 불가능 (daemon not running)" -ForegroundColor Red
    Write-Host "  해결: Docker Desktop 실행 필요" -ForegroundColor Gray
    $allPass = $false
}
Write-Host ""

# 5. NVIDIA GPU 확인
Write-Host "[5] NVIDIA GPU 지원 확인..." -ForegroundColor Cyan
try {
    $nvidiaInfo = nvidia-smi 2>$null
    Write-Host "  ✓ NVIDIA 드라이버 설치됨" -ForegroundColor Green
    
    # GPU 정보 추출
    $driverLine = $nvidiaInfo | Select-String "Driver Version"
    $cudaLine = $nvidiaInfo | Select-String "CUDA Version"
    
    if ($driverLine) {
        Write-Host "  $driverLine"
    }
    if ($cudaLine) {
        Write-Host "  $cudaLine"
    }
    
    # Docker GPU 지원 확인
    Write-Host "  확인 중: Docker GPU 지원..." -ForegroundColor Gray
    $dockerGpu = docker run --rm --gpus all `
        nvidia/cuda:12.1.1-runtime-ubuntu22.04 `
        nvidia-smi 2>$null
    
    if ($dockerGpu) {
        Write-Host "  ✓ Docker GPU 지원 활성화됨" -ForegroundColor Green
    } else {
        Write-Host "  ⚠ Docker GPU 지원 설정 필요" -ForegroundColor Yellow
        Write-Host "  해결: DOCKER_SETUP_WINDOWS.md 의 3단계 참고" -ForegroundColor Gray
    }
} catch {
    Write-Host "  ⚠ NVIDIA GPU 드라이버 미검출 (CPU 모드로 실행 가능)" -ForegroundColor Yellow
    Write-Host "  GPU 가속 원하면: https://www.nvidia.com/Download/driverDetails.aspx" -ForegroundColor Gray
}
Write-Host ""

# 6. 디스크 공간 확인
Write-Host "[6] 디스크 공간 확인 (15GB 필요)..." -ForegroundColor Cyan
try {
    $disk = Get-Volume C
    $freeGB = [math]::Round($disk.SizeRemaining / 1GB, 1)
    
    if ($freeGB -ge 15) {
        Write-Host "  ✓ 충분한 여유 공간: $freeGB GB" -ForegroundColor Green
    } else {
        Write-Host "  ✗ 디스크 공간 부족: $freeGB GB" -ForegroundColor Red
        $allPass = $false
    }
} catch {
    Write-Host "  ⚠ 디스크 공간 확인 불가" -ForegroundColor Yellow
}
Write-Host ""

# 7. Docker 이미지 크기 확인
Write-Host "[7] Docker 이미지 공간 확인..." -ForegroundColor Cyan
try {
    $dockerDf = docker system df 2>$null
    if ($dockerDf) {
        Write-Host "  현재 Docker 사용 공간:" -ForegroundColor Gray
        $lines = $dockerDf -split "`n" | Select-Object -First 10
        $lines | ForEach-Object { 
            if ($_ -match "Images|Containers") {
                Write-Host "  $_" 
            }
        }
    }
} catch {
    Write-Host "  ⚠ Docker 정보 확인 불가" -ForegroundColor Yellow
}
Write-Host ""

# 최종 결과
Write-Host "===============================================" -ForegroundColor Cyan
if ($allPass) {
    Write-Host "  ✓ 모든 요구사항 만족!" -ForegroundColor Green
} else {
    Write-Host "  ⚠ 설치 필요한 항목이 있습니다" -ForegroundColor Yellow
}
Write-Host "===============================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "다음 단계:" -ForegroundColor Cyan
Write-Host "  1. cd c:\Users\dkqhz\Desktop\new_proj"
Write-Host "  2. docker-compose build"
Write-Host "  3. docker-compose up"
Write-Host "  4. http://localhost:8501 접속"
Write-Host ""

# 상세 정보 출력 옵션
$response = Read-Host "상세 정보를 보시겠습니까? (y/n)"
if ($response -eq 'y' -or $response -eq 'Y') {
    Write-Host ""
    Write-Host "=== Docker 시스템 정보 ===" -ForegroundColor Cyan
    docker info | Select-Object -First 20
}

Write-Host ""
Read-Host "엔터를 눌러 종료..." | Out-Null
