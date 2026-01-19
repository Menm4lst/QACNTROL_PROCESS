@echo off
echo ========================================
echo   QA Control System - Setup
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python no esta instalado o no esta en PATH
    echo Por favor instala Python 3.11 o superior
    pause
    exit /b 1
)

echo [1/6] Creando entorno virtual...
python -m venv venv
if errorlevel 1 (
    echo ERROR: No se pudo crear el entorno virtual
    pause
    exit /b 1
)

echo [2/6] Activando entorno virtual...
call venv\Scripts\activate.bat

echo [3/6] Instalando dependencias...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: No se pudieron instalar las dependencias
    pause
    exit /b 1
)

echo [4/6] Configurando archivo .env...
if not exist .env (
    copy .env.example .env
    echo IMPORTANTE: Edita el archivo .env y configura las rutas DIR_AESA y DIR_PESOS
)

echo [5/6] Inicializando base de datos...
alembic upgrade head
if errorlevel 1 (
    echo ERROR: No se pudo inicializar la base de datos
    pause
    exit /b 1
)

echo [6/6] Creando usuario administrador...
python init_db.py

echo.
echo ========================================
echo   Setup completado exitosamente!
echo ========================================
echo.
echo IMPORTANTE:
echo 1. Edita .env y configura las rutas DIR_AESA y DIR_PESOS
echo 2. Ejecuta: run.bat
echo 3. Abre http://localhost:8000
echo 4. Login: admin / admin123
echo.
pause
