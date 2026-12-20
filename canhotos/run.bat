@echo off
rem Inicia o servidor em http://127.0.0.1:8000 (precisa do ambiente virtual; veja o README).
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo Ambiente virtual .venv nao encontrado. Siga o passo "Como rodar" do README.
    exit /b 1
)
".venv\Scripts\python.exe" -m uvicorn app.main:app --host 127.0.0.1 --port 8000
