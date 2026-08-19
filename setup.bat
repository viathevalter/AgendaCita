@echo off
echo ========================================================
echo    AGENDA CITA - Instalação de Dependencias
echo ========================================================
echo.

echo [1/3] Instalando dependencias do Python...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

echo.
echo [2/3] Instalando navegadores do Playwright...
playwright install chromium

echo.
echo [3/3] Instalando dependencias do Frontend (Node.js)...
cd frontend
call npm install
cd ..

echo.
echo ========================================================
echo   Instalação concluida com sucesso!
echo   Para iniciar o sistema, execute: start.bat
echo ========================================================
pause
