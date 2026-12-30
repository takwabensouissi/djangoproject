@echo off
cd /d "%~dp0"
title GestionCabinetMedical

if exist "env\Scripts\python.exe" goto install
echo === Creation de l'environnement virtuel env ===
py -3.12 --version >nul 2>&1
if errorlevel 1 goto try_uv
py -3.12 -m venv env
goto check_env

:try_uv
uv --version >nul 2>&1
if errorlevel 1 goto any_python
uv venv env --python 3.12 --seed
if not errorlevel 1 goto check_env

:any_python
py -3 --version >nul 2>&1
if errorlevel 1 goto plain_python
py -3 -m venv env
goto check_env

:plain_python
python -m venv env

:check_env
if not exist "env\Scripts\python.exe" goto no_python

:install
echo === Installation des paquets ===
"env\Scripts\python.exe" -m pip install -q -r requirements.txt
if errorlevel 1 goto failed

echo === Base de donnees ===
"env\Scripts\python.exe" manage.py migrate
if errorlevel 1 goto failed
"env\Scripts\python.exe" manage.py demo_data
if errorlevel 1 goto failed

echo === Site : http://127.0.0.1:8000/   Ctrl+C pour arreter ===
start "" /min cmd /c "timeout /t 5 /nobreak >nul & start http://127.0.0.1:8000/"
"env\Scripts\python.exe" manage.py runserver
pause
exit /b 0

:no_python
echo Python est introuvable. Installez Python 3.12 depuis python.org puis relancez.
pause
exit /b 1

:failed
echo.
echo Une etape a echoue : lisez le message ci-dessus.
pause
exit /b 1
