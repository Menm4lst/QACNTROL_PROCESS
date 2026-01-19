@echo off
echo ========================================
echo   Ejecutando Tests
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

REM Run tests
pytest -v

echo.
echo ========================================
echo Tests completados
echo ========================================
pause
