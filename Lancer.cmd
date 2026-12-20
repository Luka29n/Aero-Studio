@echo off
setlocal
cd /d "%~dp0"
docker info >nul 2>&1
if errorlevel 1 (
 echo Installe ou ouvre Docker Desktop, puis relance ce fichier.
 echo Install or start Docker Desktop and try again.
 echo https://www.docker.com/products/docker-desktop/
 pause
 exit /b 1
)
echo Premier lancement plus long / First startup downloads OpenFOAM
docker compose up -d --build --wait
if errorlevel 1 (
 echo Verifie Docker et le port 8766 / Check Docker and port 8766
 pause
 exit /b 1
)
start "" "http://127.0.0.1:8766/"
