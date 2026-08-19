#!/usr/bin/env bash
echo "========================================================"
echo "      INICIANDO SISTEMA AGENDA CITA ESPANHA 2.0"
echo "========================================================"
echo ""

if [ ! -f "backend/.env" ] && [ -f "backend/.env.example" ]; then
    echo "[INFO] Criando arquivo backend/.env..."
    cp backend/.env.example backend/.env
fi

echo "[1/2] Iniciando Backend FastAPI (porta 8000)..."
(cd backend && python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload) &
BACKEND_PID=$!

echo "[2/2] Iniciando Frontend React Vite (porta 5173)..."
(cd frontend && npm run dev) &
FRONTEND_PID=$!

echo ""
echo "========================================================"
echo "  Sistema em execução!"
echo "  Frontend: http://localhost:5173"
echo "  Backend API Docs: http://localhost:8000/docs"
echo "  Pressione CTRL+C para encerrar."
echo "========================================================"

trap "kill  ; exit" SIGINT SIGTERM
wait
