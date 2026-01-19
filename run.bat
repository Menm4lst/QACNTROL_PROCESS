@echo off
echo ========================================
echo   Iniciando QA Control System...
echo ========================================
echo.

REM Activate virtual environment
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
) else (
    echo ERROR: Entorno virtual no encontrado
    echo Ejecuta setup.bat primero
    pause
    exit /b 1
)

REM Start the application
echo Servidor iniciando en http://localhost:8000
echo.
echo Login por defecto: admin / admin123
echo.
echo Presiona Ctrl+C para detener el servidor
echo ========================================
echo.

python main.py
