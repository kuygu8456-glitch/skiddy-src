@echo off
setlocal
cd /d "%~dp0"

echo ==== Skiddy Client build (Minecraft 1.21.11 / Fabric) ====

where java >NUL 2>&1
if errorlevel 1 (
    if not defined JAVA_HOME (
        echo [ERROR] Java not found. Install JDK 21 and set JAVA_HOME.
        pause
        exit /b 1
    )
)

for /f "tokens=3" %%v in ('java -version 2^>^&1 ^| findstr /i "version"') do set JVER=%%~v
echo Detected Java: %JVER%
echo %JVER% | findstr /b "21 22 23 24 25 26" >NUL
if errorlevel 1 (
    echo [ERROR] JDK 21 or newer is required ^(found %JVER%^).
    pause
    exit /b 1
)

call gradlew.bat build --no-daemon %*
if errorlevel 1 (
    echo.
    echo [FAILED] Build failed. Scroll up for the error.
    pause
    exit /b 1
)

echo.
echo [OK] Done. Mod jar: build\libs\skiddy-5.5.jar
echo      ^(do NOT use the -sources jar^)
pause
endlocal
