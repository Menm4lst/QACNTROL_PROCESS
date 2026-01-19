# Quick Start Guide

## Instalación Rápida (Windows)

1. **Abrir PowerShell en el directorio del proyecto**

2. **Crear y activar entorno virtual**
```powershell
python -m venv venv
.\venv\Scripts\activate
```

3. **Instalar dependencias**
```powershell
pip install -r requirements.txt
```

4. **Configurar .env**
```powershell
copy .env.example .env
```

Edita `.env` y cambia las rutas:
```
DIR_AESA=C:\Tu\Ruta\AESA
DIR_PESOS=C:\Tu\Ruta\PESOS
```

5. **Inicializar base de datos**
```powershell
alembic upgrade head
```

6. **Ejecutar aplicación**
```powershell
python main.py
```

7. **Abrir navegador**
```
http://localhost:8000
```

**Login**: admin / admin123

---

## Comandos Útiles

### Desarrollo
```powershell
# Ejecutar con recarga automática
python main.py

# Ejecutar tests
pytest

# Ver cobertura de tests
pytest --cov=app tests/
```

### Base de Datos
```powershell
# Crear nueva migración
alembic revision --autogenerate -m "descripcion"

# Aplicar migraciones
alembic upgrade head

# Revertir última migración
alembic downgrade -1
```

### Producción
```powershell
# Con gunicorn (instalar primero: pip install gunicorn)
gunicorn app.main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

---

## Primera Vez

1. Login como admin
2. Ve a **Escanear** y ejecuta escaneo inicial
3. Ve a **Dashboard** para ver resultados
4. Crea test runs para las aplicaciones críticas
5. Crea usuarios adicionales si es necesario

---

## Workflow Típico

1. **Cada X días** (según configuración):
   - Revisa Dashboard para ver apps "Due"
   - Valida cada aplicación
   - Crea test run con resultado

2. **Cuando hay cambios en directorios**:
   - Ve a **Escanear**
   - Ejecuta escaneo
   - Revisa apps nuevas/retiradas/reactivadas

3. **Reporting**:
   - Usa **Exportar Apps** o **Exportar Due** para reportes
   - Importa CSV en Excel para análisis adicional

---

## Solución Rápida de Problemas

| Problema | Solución |
|----------|----------|
| No arranca | Verifica que el puerto 8000 esté libre |
| Error de DB | Ejecuta `alembic upgrade head` |
| No escanea | Verifica rutas en .env y permisos |
| Login falla | Verifica que existe usuario admin en DB |
| Tests fallan | Ejecuta `pip install -r requirements.txt` |

---

## Tips

- **Backup**: Copia `qa_control.db` regularmente
- **Performance**: SQLite funciona bien para <10,000 apps
- **Seguridad**: Cambia SECRET_KEY y password admin
- **UNC Paths**: Soportadas en Windows (\\\\servidor\\share\\path)
