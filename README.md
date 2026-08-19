# 🇪🇸 AgendaCita - Automação Inteligente de Agendamentos (Extranjería Espanha)

[![Python Version](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111.0-green.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18.3-61dafb.svg)](https://reactjs.org/)
[![Playwright](https://img.shields.io/badge/Playwright-1.44.0-red.svg)](https://playwright.dev/)
[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](https://www.gnu.org/licenses/gpl-3.0)

Sistema de alta performance para automação e monitoramento de agendamentos (*citas previas*) nos órgãos oficiais de imigração da Espanha (**Extranjería** e **Policía Nacional / CNP**).

Projetado para operar de forma individual ou multi-usuário (Fila Multi-NIE), com suporte nativo a **Certificados Digitais (`.pfx` / `.p12`)**, agendador de horários de pico (**Cron**), resolução automatizada de captchas e interface web moderna em **React + FastAPI**.

---

## ✨ Principais Funcionalidades

- 🚀 **Automação Completa com Playwright**: Navegação ultrarrápida, com suporte a modos *headless* ou visível, evasão de bloqueios e preenchimento automático.
- 🔏 **Suporte a Certificado Digital (`.pfx` / `.p12`)**: Autenticação automatizada nos portais governamentais com certificado digital do titular ou representante.
- 👥 **Fila Multi-NIE**: Cadastre múltiplos clientes/processos e dispare buscas individuais ou em lote com um único clique.
- ⏰ **Agendador Inteligente (Cron de Horários de Pico)**: Regras pré-programadas para os horários de liberação de lotes de citas (ex: Quintas e Sextas-Feiras às 08:55 AM, madrugada e trocas de turno).
- 🧩 **Resolução de Captcha**: Integração com Anti-Captcha para resolução automática de reCAPTCHA v2/v3 e Image Captchas.
- 📊 **Console de Logs em Tempo Real**: Acompanhe cada etapa do robô passo a passo e exporte relatórios em `.txt` ou `.json`.
- 🎨 **Interface Moderna**: Painel web responsivo em React com tema Claro e Escuro, estatísticas e gerenciamento completo.

---

## 🏛️ Trâmites e Províncias Suportados

Suporta todas as **52 províncias da Espanha** (Barcelona, Madrid, Valencia, Alicante, Málaga, etc.) e os principais trâmites:
* **4010** - POLICIA: Toma de Huellas (Expedición de Tarjeta / TIE)
* **4036** - POLICIA: Recogida de Tarjeta de Identidad de Extranjero (TIE)
* **4078** - POLICIA: Solicitud de Asilo / Protección Internacional
* **4037** - POLICIA: Carta de Invitación
* **4038** - POLICIA: Certificado de Registro de Ciudadano U.E.
* **4096 / 4079 / 4031** - POLICIA: Asignación e Certificados de NIE
* **4049** - POLICIA: Certificados de Residencia / No Residencia / Concordancia
* **20** - POLICIA: Autorización de Regreso
* **4094** - POLICIA: Tarjeta Brexit (Acuerdo de Retirada)
* **4047** - POLICIA: Expedición de Tarjetas Autorización DGM

---

## 🚀 Inicialização Rápida (1-Clique)

### No Windows:
1. Clone o repositório:
   ```bash
   git clone https://github.com/viathevalter/AgendaCita.git
   cd AgendaCita
   ```
2. Execute o instalador de dependências:
   ```cmd
   setup.bat
   ```
3. Inicie o sistema:
   ```cmd
   start.bat
   ```

### No Linux / macOS / WSL:
1. Clone o repositório:
   ```bash
   git clone https://github.com/viathevalter/AgendaCita.git
   cd AgendaCita
   ```
2. Dê permissão e instale:
   ```bash
   chmod +x setup.sh start.sh
   ./setup.sh
   ```
3. Inicie o sistema:
   ```bash
   ./start.sh
   ```

Acesse a interface no seu navegador: **`http://localhost:5173`**  
A documentação da API Swagger estará em: **`http://localhost:8000/docs`**

---

## 🛠️ Instalação Manual Passo a Passo

Caso prefira rodar manualmente cada componente:

### 1. Pré-requisitos
- **Python 3.10+** instalado ([download python.org](https://www.python.org/))
- **Node.js 18+** instalado ([download nodejs.org](https://nodejs.org/))

### 2. Backend (FastAPI + Playwright)
```bash
# Na raiz do projeto ou dentro da pasta /backend
pip install -r requirements.txt

# Instalar os navegadores do Playwright
playwright install chromium

# Iniciar o servidor Backend
cd backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 3. Frontend (React + Vite)
```bash
# Em um novo terminal, entre na pasta /frontend
cd frontend
npm install
npm run dev
```

---

## ⚙️ Configurações e Certificados Digitais

1. **Certificado Digital (`.pfx` / `.p12`)**:
   - Você pode configurar o caminho do certificado padrão na aba **Configurações & Certificados** do painel ou informar um certificado específico por cliente ao cadastrá-lo.
   - *Nota de Segurança:* Certificados digitais e arquivos `.pfx` nunca são enviados ao GitHub (protegidos pelo `.gitignore`).

2. **Chave Anti-Captcha (Opcional, porém recomendada)**:
   - Cadastre sua chave API no painel ou crie o arquivo `backend/.env`:
   ```env
   ANTICAPTCHA_API_KEY=sua_chave_anti_captcha_aqui
   ```

---

## 🤖 Uso no Google Antigravity

Se você ou sua equipe estiverem utilizando o assistente **Antigravity**:
1. Abra a pasta do projeto no Antigravity.
2. Peça ao agente para executar o `setup.bat` ou instalar as dependências.
3. Inicie o backend e o frontend para gerenciar as citas diretamente pela interface web integrada.

---

## 📂 Estrutura do Projeto

```
AgendaCita/
├── backend/                  # Servidor REST FastAPI + Robô Playwright
│   ├── app/
│   │   ├── bot/              # Motor Playwright da Extranjería
│   │   ├── auth.py           # Autenticação e tokens
│   │   ├── config.py         # Configurações do servidor
│   │   ├── database.py       # Gerenciador do banco SQLite
│   │   ├── main.py           # Rotas da API REST
│   │   └── scheduler.py      # Agendador de tarefas Cron
│   ├── requirements.txt      # Dependências Python
│   └── .env.example          # Modelo de variáveis de ambiente
├── frontend/                 # Interface Web React + Vite
│   ├── src/                  # Código fonte da interface
│   ├── package.json          # Dependências Node.js
│   └── vite.config.js        # Configuração do Vite e proxy
├── bcncita/                  # Módulos legados do bot
├── setup.bat / setup.sh      # Scripts de instalação rápida
├── start.bat / start.sh      # Scripts de inicialização em 1 clique
├── requirements.txt          # Dependências raiz
└── README.md                 # Esta documentação
```

---

## 🤝 Contribuições

Contribuições, sugestões e melhorias são muito bem-vindas!
1. Faça um Fork do projeto
2. Crie uma branch para sua funcionalidade (`git checkout -b feature/NovaFuncionalidade`)
3. Faça commit das suas alterações (`git commit -m 'feat: Adiciona NovaFuncionalidade'`)
4. Envie para o branch (`git push origin feature/NovaFuncionalidade`)
5. Abra um Pull Request

---

## ⚖️ Licença

Este projeto está sob a licença GNU General Public License v3.0 (GPL-3.0). Consulte o arquivo [LICENSE](LICENSE) para mais detalhes.
