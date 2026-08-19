#!/usr/bin/env bash
echo "========================================================"
echo "   AGENDA CITA - Instalação de Dependências"
echo "========================================================"
echo ""

echo "[1/3] Instalando dependências do Python..."
python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt

echo ""
echo "[2/3] Instalando navegadores do Playwright..."
playwright install chromium

echo ""
echo "[3/3] Instalando dependências do Frontend (Node.js)...
cd frontend && npm install && cd ..

echo ""
echo "========================================================"
echo "  Instalação concluída com sucesso!"
echo "  Para iniciar o sistema, execute: ./start.sh"
echo "========================================================"
