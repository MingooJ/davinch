@echo off
REM Windows Docker 설치 상태 확인 스크립트
REM 관리자 권한 필수

echo.
echo ===============================================
echo   Windows Docker 설치 상태 확인
echo ===============================================
echo.

REM 1. WSL2 확인
echo [1] WSL2 설치 상태 확인...
wsl --list --verbose >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo   ^✓ WSL2 설치됨
    wsl --list --verbose
) else (
    echo   ✗ WSL2 미설치
    echo   해결: DOCKER_SETUP_WINDOWS.md 의 1단계 참고
)
echo.

REM 2. Docker 설치 확인
echo [2] Docker Desktop 설치 상태 확인...
docker --version >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo   ^✓ Docker 설치됨
    docker --version
) else (
    echo   ✗ Docker 미설치
    echo   해결: DOCKER_SETUP_WINDOWS.md 의 2단계 참고
    goto :END
)
echo.

REM 3. Docker Compose 확인
echo [3] Docker Compose 설치 상태 확인...
docker-compose --version >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo   ^✓ Docker Compose 설치됨
    docker-compose --version
) else (
    echo   ✗ Docker Compose 미설치
    echo   해결: 대부분 Docker Desktop에 포함됨
)
echo.

REM 4. Docker 데몬 실행 확인
echo [4] Docker 데몬 실행 상태 확인...
docker ps >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo   ^✓ Docker 데몬 실행 중
) else (
    echo   ✗ Docker 불가능 (daemon not running)
    echo   해결: Docker Desktop 실행 필요
    goto :END
)
echo.

REM 5. NVIDIA GPU 확인
echo [5] NVIDIA GPU 지원 확인...
nvidia-smi >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo   ^✓ NVIDIA 드라이버 설치됨
    nvidia-smi | findstr "Driver Version" || nvidia-smi | head -n1
    
    REM GPU Docker 지원 확인
    docker run --rm --gpus all nvidia/cuda:12.1.1-runtime-ubuntu22.04 nvidia-smi >nul 2>&1
    if %ERRORLEVEL% EQU 0 (
        echo   ^✓ Docker GPU 지원 활성화됨
    ) else (
        echo   ⚠ Docker GPIO 지원 설정 필요
        echo   해결: DOCKER_SETUP_WINDOWS.md 의 3단계 참고
    )
) else (
    echo   ⚠ NVIDIA GPU 드라이버 미검출 (CPU 모드로 실행 가능)
    echo   GPU 가속 원하면: https://www.nvidia.com/Download/driverDetails.aspx
)
echo.

REM 6. 디스크 공간 확인
echo [6] 디스크 공간 확인 (15GB 필요)...
for /f "tokens=3" %%a in ('dir c:\ ^| find "bytes free"') do (
    set /a FREE_GB=%%a/1024/1024/1024
    if %FREE_GB% GEQ 15 (
        echo   ^✓ 충분한 여유 공간 ^(%FREE_GB%GB^)
    ) else (
        echo   ✗ 디스크 공간 부족 ^(%FREE_GB%GB^)
    )
)
echo.

echo ===============================================
echo   검사 완료!
echo ===============================================
echo.
echo 다음 단계:
echo   1. docker-compose up -d
echo   2. docker-compose logs -f
echo   3. http://localhost:8501 접속
echo.
pause

goto :END

:END
echo.
