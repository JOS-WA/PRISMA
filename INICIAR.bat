@echo off
setlocal
cd /d "%~dp0"
title Pistas 0.1 - Inicio
set PYTHONNOUSERSITE=1
set PYTHONPATH=
set "PY=.venv\Scripts\python.exe"
if exist "%PY%" goto check
for %%V in ("py -3.12" "py -3.11" "python") do (
  %%~V -c "import sys,tkinter;sys.exit(0 if sys.version_info[:2] in [(3,11),(3,12)] and sys.maxsize>2**32 else 1)" >nul 2>&1
  if not errorlevel 1 (
    %%~V -m venv .venv
    if errorlevel 1 goto error
    goto check
  )
)
echo Necesitas Python 3.12 o 3.11 de 64 bits con Tcl/Tk.
echo Instala Python desde python.org o ejecuta:
echo winget install -e --id Python.Python.3.12
echo Despues vuelve a abrir INICIAR.bat
pause
exit /b 1
:check
if exist ".venv\ok01" goto run
echo Preparando Pistas. La primera descarga puede tardar varios minutos.
"%PY%" -m pip --log instalacion.log install --no-cache-dir --timeout 120 -r requirements.txt
if errorlevel 1 goto error
"%PY%" -c "import motor,tkinter"
if errorlevel 1 goto error
echo OK>.venv\ok01
:run
echo Manten esta ventana abierta mientras usas Pistas.
"%PY%" app.py
if errorlevel 1 goto error
exit /b 0
:error
echo No se pudo iniciar. Consulta LEEME.txt y el mensaje anterior.
pause
exit /b 1
