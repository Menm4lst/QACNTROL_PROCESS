# Installation Guide - Guía de Instalación

## Método 1: Instalación Automática (Recomendado - Windows)

### Paso 1: Abrir PowerShell
1. Presiona `Win + X`
2. Selecciona "Windows PowerShell" o "Terminal"
3. Navega al directorio del proyecto:
```powershell
cd "C:\Users\Aaron\OneDrive\Desktop\PROYECTOS DEV\QA APPS"
```

### Paso 2: Ejecutar Setup
```powershell
.\setup.bat
```

Este script hará automáticamente:
- ✅ Crear entorno virtual
- ✅ Instalar dependencias
- ✅ Crear archivo .env
- ✅ Inicializar base de datos
- ✅ Crear usuario admin

### Paso 3: Configurar Rutas
Edita el archivo `.env` y cambia estas líneas:
```
DIR_AESA=C:\Tu\Ruta\Real\AESA
DIR_PESOS=C:\Tu\Ruta\Real\PESOS
```

### Paso 4: Iniciar Aplicación
```powershell
.\run.bat
```

### Paso 5: Abrir Navegador
Abre: http://localhost:8000

Login: `admin` / `admin123`

---

## Método 2: Instalación Manual

### Requisitos Previos
- Python 3.11 o superior instalado
- pip actualizado

### Paso 1: Crear Entorno Virtual
```powershell
python -m venv venv
```

### Paso 2: Activar Entorno Virtual

**Windows (PowerShell):**
```powershell
.\venv\Scripts\activate
```

**Windows (CMD):**
```cmd
venv\Scripts\activate.bat
```

**Linux/Mac:**
```bash
source venv/bin/activate
```

### Paso 3: Instalar Dependencias
```powershell
pip install -r requirements.txt
```

Deberías ver instalarse:
- fastapi
- uvicorn
- sqlalchemy
- alembic
- passlib
- jinja2
- pytest
- y más...

### Paso 4: Configurar Variables de Entorno
```powershell
copy .env.example .env
```

Edita `.env` con un editor de texto:
```env
# IMPORTANTE: Cambia estas rutas
DIR_AESA=C:\Ruta\Real\AESA
DIR_PESOS=C:\Ruta\Real\PESOS

# IMPORTANTE: Cambia esto en producción
SECRET_KEY=tu-clave-secreta-aleatoria-aqui
```

### Paso 5: Inicializar Base de Datos

**Ejecutar migraciones:**
```powershell
alembic upgrade head
```

Deberías ver:
```
INFO  [alembic.runtime.migration] Running upgrade  -> 001
```

**Crear usuario admin:**
```powershell
python init_db.py
```

Deberías ver:
```
✅ Tablas creadas
✅ Usuario administrador creado
```

### Paso 6: Ejecutar Aplicación
```powershell
python main.py
```

Deberías ver:
```
🚀 QA Control System started!
📊 Dashboard: http://localhost:8000
👤 Default login: admin / admin123
INFO:     Uvicorn running on http://127.0.0.1:8000
```

### Paso 7: Acceder
1. Abre navegador
2. Ve a: http://localhost:8000
3. Login con: `admin` / `admin123`

---

## Verificación de Instalación

### 1. Verificar Python
```powershell
python --version
```
Debe mostrar: `Python 3.11.x` o superior

### 2. Verificar pip
```powershell
pip --version
```

### 3. Verificar Instalación de Dependencias
```powershell
pip list
```
Debe mostrar todas las dependencias instaladas

### 4. Verificar Base de Datos
Después de ejecutar migraciones, debe existir:
```
qa_control.db
```

### 5. Ejecutar Tests
```powershell
pytest
```
Debe pasar todos los tests (24+)

---

## Solución de Problemas Comunes

### Error: "Python no está en PATH"
**Solución:**
1. Reinstala Python
2. Durante instalación, marca "Add Python to PATH"
3. O agrega manualmente a PATH del sistema

### Error: "No module named 'app'"
**Solución:**
```powershell
# Asegúrate de estar en el directorio raíz
cd "C:\Users\Aaron\OneDrive\Desktop\PROYECTOS DEV\QA APPS"
```

### Error: "Permission denied" al escanear
**Solución:**
1. Verifica que las rutas en `.env` sean correctas
2. Verifica que tengas permisos de lectura en esos directorios
3. Prueba con rutas locales primero

### Error: "Port 8000 already in use"
**Solución:**

**Opción 1 - Matar proceso:**
```powershell
# Encontrar proceso
netstat -ano | findstr :8000

# Matar proceso (reemplaza <PID> con el número real)
taskkill /PID <PID> /F
```

**Opción 2 - Usar otro puerto:**
Edita `main.py` línea del puerto:
```python
uvicorn.run("app.main:app", host="127.0.0.1", port=8001, reload=settings.debug)
```

### Error: "Alembic command not found"
**Solución:**
```powershell
# Asegúrate de que el entorno virtual esté activado
.\venv\Scripts\activate

# Reinstala alembic
pip install alembic
```

### Error: Base de datos corrupta
**Solución:**
```powershell
# Eliminar base de datos
del qa_control.db

# Recrear
alembic upgrade head
python init_db.py
```

---

## Desinstalación

### Opción 1: Mantener código, eliminar datos
```powershell
# Eliminar base de datos
del qa_control.db

# Eliminar entorno virtual
rmdir /s venv

# Eliminar .env
del .env
```

### Opción 2: Eliminar todo
```powershell
# Navega al directorio padre
cd ..

# Elimina toda la carpeta
rmdir /s "QA APPS"
```

---

## Actualización

Si hay una nueva versión:

```powershell
# Activar entorno virtual
.\venv\Scripts\activate

# Actualizar dependencias
pip install -r requirements.txt --upgrade

# Ejecutar migraciones pendientes
alembic upgrade head

# Reiniciar aplicación
python main.py
```

---

## Configuración Avanzada

### Cambiar Puerto
Edita `main.py`:
```python
uvicorn.run("app.main:app", host="127.0.0.1", port=TU_PUERTO)
```

### Cambiar Base de Datos a PostgreSQL
Edita `.env`:
```env
DATABASE_URL=postgresql://user:password@localhost/qa_control
```

Instala driver:
```powershell
pip install psycopg2-binary
```

### Habilitar Logs
Edita `app/config.py`:
```python
debug: bool = True  # Activar logs detallados
```

### Cambiar Tiempo de Sesión
Edita `.env`:
```env
SESSION_EXPIRE_MINUTES=1440  # 24 horas
```

---

## Siguiente Paso

Una vez instalado:
1. ✅ Lee [README.md](README.md) para entender el sistema
2. ✅ Lee [QUICK_START.md](QUICK_START.md) para uso diario
3. ✅ Lee [API_DOCS.md](API_DOCS.md) si necesitas integración

---

## Soporte

Si encuentras problemas:
1. Verifica esta guía
2. Revisa [README.md](README.md) sección Troubleshooting
3. Ejecuta tests: `pytest`
4. Revisa logs en terminal

---

**¡Listo para usar!** 🚀
