# QA Control System

Sistema local de control de calidad para gestionar y rastrear aplicaciones almacenadas en repositorios de servidores de archivos.

## 🎯 Características

- **Importación Automática**: Escanea directorios raíz (AESA y PESOS) e importa aplicaciones automáticamente
- **Gestión de Estado**: Control de estados QA (Pending, OK, FAIL, Blocked)
- **Ciclo de Vida**: Gestión completa (Active, Deprecated, Retired, Archived)
- **Revalidación**: Alertas automáticas basadas en días configurables (default: 60 días)
- **Test Runs**: Registro detallado de pruebas con evidencia y versionado
- **Control de Acceso**: Sistema de autenticación con roles (Admin, Tester, Viewer)
- **Reportes**: Exportación CSV de aplicaciones y reportes de vencimiento
- **Auditoría**: Log completo de todas las acciones del sistema

## 🛠️ Stack Tecnológico

- **Backend**: Python 3.11+, FastAPI, Uvicorn
- **Base de Datos**: SQLite con SQLAlchemy 2.0
- **Migraciones**: Alembic
- **Autenticación**: Session-based con cookies + bcrypt
- **Frontend**: Jinja2 templates + CSS vanilla
- **Testing**: pytest

## 📋 Requisitos

- Python 3.11 o superior
- pip

## 🚀 Instalación

### 1. Clonar o descargar el proyecto

```bash
cd "C:\Users\Aaron\OneDrive\Desktop\PROYECTOS DEV\QA APPS"
```

### 2. Crear entorno virtual

```bash
python -m venv venv
```

### 3. Activar entorno virtual

**Windows:**
```bash
venv\Scripts\activate
```

**Linux/Mac:**
```bash
source venv/bin/activate
```

### 4. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 5. Configurar variables de entorno

Copia el archivo `.env.example` a `.env` y configura las variables:

```bash
copy .env.example .env
```

Edita `.env` y configura:

```env
# Application Settings
APP_NAME="QA Control System"
SECRET_KEY=your-secret-key-change-this-in-production
DEBUG=True

# Database
DATABASE_URL=sqlite:///./qa_control.db

# Directory Scanning Roots
DIR_AESA=C:\Path\To\AESA\Root
DIR_PESOS=C:\Path\To\PESOS\Root

# Session Settings
SESSION_EXPIRE_MINUTES=480

# Default Admin User
DEFAULT_ADMIN_USERNAME=admin
DEFAULT_ADMIN_PASSWORD=admin123
```

**IMPORTANTE**: Cambia las rutas `DIR_AESA` y `DIR_PESOS` a las rutas reales de tus directorios.

### 6. Ejecutar migraciones de base de datos

```bash
alembic upgrade head
```

### 7. Iniciar la aplicación

```bash
python main.py
```

La aplicación estará disponible en: **http://localhost:8000**

## 👤 Primer Acceso

Por defecto se crea un usuario administrador:
- **Usuario**: admin
- **Contraseña**: admin123

**¡IMPORTANTE!** Cambia esta contraseña después del primer inicio de sesión.

## 📖 Uso

### Dashboard

El dashboard muestra:
- Estadísticas generales (Total apps, Due, Pending, OK, FAIL, Blocked, Retired)
- Lista de aplicaciones por validar (top 20)

### Gestión de Aplicaciones

#### Ver Listado
- Navega a **Aplicaciones**
- Filtra por: nombre, estado, tier, ciclo de vida, directorio
- Opción "Solo Due" para ver solo apps pendientes de validación

#### Detalle de Aplicación
- Click en cualquier aplicación para ver detalles
- Información general (ruta, tier, licencia, notas, KB link)
- Estado de validación (última prueba, próxima due, días vencido)
- Crear test runs (requiere rol Tester o Admin)
- Historial completo de test runs

#### Crear Test Run
1. Ve al detalle de la aplicación
2. Completa el formulario:
   - **Resultado**: OK, FAIL o Blocked
   - **Ambiente**: Ej: Producción, Desarrollo
   - **Versión KB**: Ej: v1.2.3
   - **Evidencia**: URL o ruta del archivo
   - **Detalle**: Descripción de los pasos y resultados
3. Al guardar, se actualiza automáticamente:
   - Estado de la aplicación
   - Fecha de última prueba
   - Próxima fecha due (hoy + días configurados)

### Escaneo de Directorios

**Solo Admin**

1. Navega a **Escanear**
2. Selecciona directorios (AESA, PESOS o ambos)
3. Click en **Iniciar Escaneo**

**¿Qué hace el escaneo?**
- **Crear**: Nuevas aplicaciones encontradas (status=Pending, lifecycle=Active)
- **Actualizar**: Nombres de carpetas si cambiaron
- **Retirar**: Apps no encontradas (lifecycle=Retired, guarda razón)
- **Reactivar**: Apps retiradas que vuelven a aparecer

### Gestión de Usuarios

**Solo Admin**

1. Navega a **Usuarios**
2. Crear nuevo usuario:
   - Usuario
   - Contraseña
   - Rol (Admin, Tester, Viewer)
3. Eliminar usuarios (no puedes eliminarte a ti mismo)

### Roles y Permisos

- **Viewer**: Solo lectura, puede ver todo pero no modificar
- **Tester**: Viewer + crear test runs, cambiar estados de apps
- **Admin**: Tester + gestionar usuarios, escanear directorios, editar todo

### Exportar Datos

- **Exportar Apps**: CSV con todas las aplicaciones
- **Exportar Due**: CSV solo con aplicaciones pendientes de validación

## 🗂️ Estructura del Proyecto

```
QA APPS/
├── app/
│   ├── routes/          # Rutas FastAPI
│   │   ├── auth.py      # Autenticación
│   │   ├── apps.py      # APIs de aplicaciones
│   │   ├── scan.py      # APIs de escaneo
│   │   ├── users.py     # APIs de usuarios
│   │   └── web.py       # Rutas web (templates)
│   ├── services/        # Lógica de negocio
│   │   ├── auth_service.py
│   │   ├── app_service.py
│   │   ├── due_service.py
│   │   └── scan_service.py
│   ├── static/          # CSS, JS
│   │   └── style.css
│   ├── templates/       # Templates Jinja2
│   │   ├── base.html
│   │   ├── login.html
│   │   ├── dashboard.html
│   │   ├── apps_list.html
│   │   ├── app_detail.html
│   │   ├── scan.html
│   │   └── users.html
│   ├── config.py        # Configuración
│   ├── database.py      # Conexión DB
│   ├── dependencies.py  # Dependencias FastAPI
│   ├── models.py        # Modelos SQLAlchemy
│   ├── schemas.py       # Schemas Pydantic
│   └── main.py          # App FastAPI
├── alembic/             # Migraciones
│   ├── versions/
│   │   └── 001_initial_schema.py
│   └── env.py
├── tests/               # Tests unitarios
│   ├── conftest.py
│   ├── test_auth_service.py
│   ├── test_due_service.py
│   ├── test_scan_service.py
│   └── test_app_service.py
├── main.py              # Punto de entrada
├── requirements.txt     # Dependencias
├── alembic.ini         # Config Alembic
├── .env.example        # Plantilla de variables
├── .gitignore
└── README.md
```

## 🧪 Ejecutar Tests

```bash
pytest
```

Para ver cobertura:
```bash
pytest --cov=app tests/
```

## 📊 Modelo de Datos

### Tabla: apps
- Información de aplicaciones
- Estados QA y ciclo de vida
- Configuración de revalidación
- Campos de retiro

### Tabla: test_runs
- Historial de pruebas
- Resultados, evidencia, versiones KB
- Trazabilidad completa

### Tabla: users
- Usuarios del sistema
- Roles y permisos
- Contraseñas hasheadas

### Tabla: audit_log
- Log de auditoría
- Todas las acciones importantes
- Actor, entidad, detalles

## 🔒 Seguridad

- Contraseñas hasheadas con bcrypt
- Tokens de sesión firmados con itsdangerous
- Cookies httponly
- Control de acceso por roles
- SQL injection protegido por SQLAlchemy

## 📝 Reglas de Negocio

### Revalidación
1. Al crear test run con resultado OK/FAIL/Blocked:
   - `status` se actualiza según resultado
   - `last_tested_at` = hoy
   - `next_due_at` = hoy + `revalidate_every_days`

2. App está "Due" si:
   - `lifecycle` = Active o Deprecated
   - `status` = Pending O `next_due_at` <= hoy

3. Apps Retired/Archived NO aparecen en lista due

### Escaneo
1. **Nueva app**: Se crea con status=Pending, lifecycle=Active, tier=Normal

2. **App existente**: Solo actualiza nombre si cambió

3. **App no encontrada**: Si lifecycle=Active/Deprecated → marca Retired con timestamp y razón

4. **App reaparece**: Si estaba Retired → marca Active y limpia campos de retiro

## 🐛 Troubleshooting

### Error: No module named 'app'
```bash
# Asegúrate de estar en el directorio raíz del proyecto
cd "C:\Users\Aaron\OneDrive\Desktop\PROYECTOS DEV\QA APPS"
```

### Error: No such table
```bash
# Ejecuta las migraciones
alembic upgrade head
```

### Error: Permission denied al escanear
- Verifica que las rutas en `.env` sean accesibles
- Asegúrate de tener permisos de lectura en los directorios

### Error: Port 8000 already in use
```bash
# En Windows, encuentra el proceso
netstat -ano | findstr :8000
# Mata el proceso
taskkill /PID <PID> /F
```

## 🚀 Despliegue en Producción

### Cambios recomendados para producción:

1. **Seguridad**:
   - Cambiar `SECRET_KEY` en `.env`
   - Cambiar contraseña admin por defecto
   - Poner `DEBUG=False`

2. **Base de datos**:
   - Considerar PostgreSQL para mejor concurrencia
   - Hacer backups regulares de `qa_control.db`

3. **Servidor**:
   - Usar gunicorn o similar
   - Configurar HTTPS
   - Poner detrás de nginx/apache

4. **Monitoreo**:
   - Logs a archivo
   - Monitoreo de errores
   - Alertas automáticas

## 📞 Soporte

Para problemas o preguntas:
1. Revisa esta documentación
2. Revisa los logs de la aplicación
3. Ejecuta los tests para verificar integridad

## 📄 Licencia

Este proyecto es de uso interno.

---

**Desarrollado con ❤️ usando FastAPI, SQLAlchemy y Python**
