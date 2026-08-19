@echo off
echo ========================================================
echo       INICIANDO SISTEMA AGENDA CITA ESPANHA 2.0
echo ========================================================
echo.

if not exist "backend\.env" (
    if exist "backend\.env.example" (
        echo [INFO] Criando arquivo backend\.env a partir de .env.example...
        copy "backend\.env.example" "backend\.env"
    )
)

echo [1/2] Iniciando Backend FastAPI na porta 8000...
start "AgendaCita - Backend (FastAPI)" cmd /k "cd backend && python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"

echo [2/2] Iniciando Frontend React (Vite) na porta 5173...
start "AgendaCita - Frontend (Vite)" cmd /k "cd frontend && npm run dev"

echo.
echo ========================================================
echo   Tudo pronto!
echo   Interface Web disponivel em: http://localhost:5173
echo   Documentacao da API (Swagger): http://localhost:8000/docs
echo ========================================================
pause
