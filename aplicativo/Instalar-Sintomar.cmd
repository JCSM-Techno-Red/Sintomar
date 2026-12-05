@echo off
setlocal
cd /d "%~dp0" || exit /b 1
py -3.12 -B setup_local.py
exit /b %errorlevel%
