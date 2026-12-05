@echo off
setlocal
cd /d "%~dp0" || exit /b 1
if exist ".venv\Scripts\python.exe" (
  ".venv\Scripts\python.exe" -B setup_local.py --verificar && goto abrir
)
call Instalar-Sintomar.cmd || exit /b 1
:abrir
".venv\Scripts\python.exe" -B iniciar.py %*
exit /b %errorlevel%
