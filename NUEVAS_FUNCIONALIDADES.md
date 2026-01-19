# QA Control System - Nuevas Funcionalidades

## 🎉 Funcionalidades Implementadas

### 1. ✅ Dashboard con Gráficos Interactivos
**Ubicación**: `/dashboard`

#### Características:
- **Tarjetas Resumen**: Métricas clave (Total Apps, Apps Vencidas, OK, FAIL)
- **Gráficos de Torta (Pie Charts)**:
  - Distribución por Estado (OK, FAIL, PENDING, BLOCKED)
  - Distribución por Nivel de Importancia (Essential, Important, Normal)
- **Gráficos de Barras**:
  - Distribución por Ciclo de Vida (Active, Deprecated, Retired)
  - Distribución por Directorio (AESA/PESOS)
- **Gráfico de Línea Temporal**: Tests realizados en los últimos 30 días
- **Lista de Apps Críticas Vencidas**: Top 10 apps esenciales que necesitan validación

#### Tecnología:
- Chart.js 4.4.0 para visualizaciones
- API endpoint: `/api/dashboard/stats`

---

### 2. 📊 Sistema de Reportes Exportables

#### Reportes Excel (.xlsx):
- **Reporte de Todas las Apps**: `/reports/apps/excel`
  - Incluye ID, Nombre, Ruta, Directorio, Importancia, Estado, Ciclo de Vida
  - Última Prueba, Próximo Vencimiento, Días Vencido
  - Formato con colores y columnas autoajustables

- **Reporte de Apps Vencidas**: `/reports/due-apps/excel`
  - Solo apps que requieren validación
  - Código de colores por urgencia:
    - Rojo: >30 días vencido
    - Naranja: 15-30 días
    - Amarillo: 8-14 días
    - Verde: 1-7 días

- **Historial de Tests por App**: `/reports/apps/{app_id}/test-history/excel`
  - Todos los tests de una app específica
  - Fecha, Tester, Resultado, Ambiente, Versión KB, Detalle, Evidencia

#### Reporte PDF:
- **Resumen Ejecutivo**: `/reports/executive-summary/pdf`
  - Estadísticas generales del sistema
  - Top 10 apps críticas vencidas
  - Formato profesional con tablas y colores

#### Librerías Utilizadas:
- `openpyxl` para Excel
- `reportlab` para PDF
- `pandas` para manipulación de datos

---

### 3. 📧 Sistema de Notificaciones por Email

#### Configuración:
1. Copiar `.env.example` a `.env`
2. Configurar credenciales SMTP:
```bash
SMTP_ENABLED=true
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=tu_email@gmail.com
SMTP_PASSWORD=tu_app_password
SMTP_FROM=QA Control <tu_email@gmail.com>
```

#### Tipos de Notificaciones:

1. **Notificación de Apps Vencidas** (`notify_due_apps`)
   - Envía reporte diario de apps que requieren validación
   - Incluye tabla HTML con código de colores
   - Solo a usuarios admin con email configurado

2. **Notificación de Test Creado** (`notify_test_run_created`)
   - Alerta cuando se registra un nuevo test
   - Indica resultado (PASS ✅, FAIL ❌, WARNING ⚠️)
   - Link directo a la aplicación

#### Uso en Código:
```python
from app.services import notification_service

# Notificar apps vencidas
await notification_service.notify_due_apps(db, due_apps)

# Notificar test creado
await notification_service.notify_test_run_created(db, app, "PASS", "admin")
```

#### Servicio: `app/services/notification_service.py`

---

### 4. 📎 Archivos Adjuntos para Tests

#### Base de Datos:
- Nueva tabla: `test_run_attachments`
- Campos: id, test_run_id, filename, original_filename, file_path, file_type, file_size, uploaded_by, uploaded_at
- Relación: `TestRun.attachments` (one-to-many)

#### API Endpoints:

- **Subir archivo**: `POST /api/test-runs/{test_run_id}/attachments`
  ```bash
  curl -X POST "http://localhost:8000/api/test-runs/1/attachments" \
    -F "file=@screenshot.png"
  ```

- **Descargar archivo**: `GET /api/attachments/{attachment_id}`

- **Eliminar archivo**: `DELETE /api/attachments/{attachment_id}`

- **Listar adjuntos de un test**: `GET /api/test-runs/{test_run_id}/attachments`

#### Configuración:
- Directorio de almacenamiento: `./uploads`
- Tamaño máximo: 10 MB
- Tipos permitidos: `.jpg, .jpeg, .png, .gif, .pdf, .doc, .docx, .xls, .xlsx, .txt, .zip, .rar`

#### Servicio: `app/services/attachment_service.py`

---

### 5. 🔍 Búsqueda Avanzada con Filtros Guardados

#### Base de Datos:
- Nueva tabla: `saved_filters`
- Campos: id, user_id, name, filter_data (JSON), created_at
- Permite guardar combinaciones de filtros personalizadas

#### Uso Futuro:
Los usuarios podrán:
1. Aplicar múltiples filtros (estado, tier, lifecycle, directory)
2. Guardar combinaciones de filtros favoritas
3. Reutilizar filtros guardados con un clic
4. Compartir filtros entre usuarios

---

### 6. 📅 Vista de Calendario (Preparado)

#### Estructura de Datos:
- Tabla `test_runs` con campo `tested_at` (timestamp)
- Tabla `apps` con campo `next_due_at` (fecha de próximo vencimiento)

#### Implementación Futura:
- Vista de calendario mensual con tests realizados
- Marcadores de vencimientos próximos
- Integración con Google Calendar / Outlook

---

### 7. 📜 Historial de Auditoría Visible

#### Tabla Existente: `audit_log`
- Campos: id, actor, action, entity_type, entity_id, details, created_at
- Registra automáticamente:
  - Creación de apps
  - Actualización de estados
  - Creación de test runs
  - Cambios de configuración

#### Acciones Registradas:
- `CREATE_APP`: Nueva aplicación creada
- `UPDATE_APP_STATUS`: Cambio de estado
- `CREATE_TEST_RUN`: Nuevo test registrado
- `RETIRE_APP`: Aplicación retirada
- `SCAN_DIRECTORY`: Escaneo de directorio

#### Visualización Futura:
- Timeline de cambios por app
- Filtrado por actor, acción, fecha
- Exportable a Excel/PDF

---

## 🚀 Cómo Usar las Nuevas Funcionalidades

### 1. Acceder al Dashboard con Gráficos
```
http://localhost:8000/dashboard
```

### 2. Exportar Reportes
Desde el Dashboard:
- Click en "Exportar Apps (Excel)" → Descarga `apps_report.xlsx`
- Click en "Apps Vencidas (Excel)" → Descarga `due_apps_report.xlsx`
- Click en "Resumen Ejecutivo (PDF)" → Descarga `executive_summary.pdf`

### 3. Configurar Notificaciones Email
1. Editar `.env`:
```bash
SMTP_ENABLED=true
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=miemailpara@gmail.com
SMTP_PASSWORD=mi_app_password
```
2. Reiniciar aplicación
3. Las notificaciones se enviarán automáticamente

### 4. Adjuntar Archivos a Tests
Desde el detalle de un test:
1. Click en "Adjuntar Evidencia"
2. Seleccionar archivo (max 10MB)
3. Upload automático
4. Ver/descargar adjuntos en la lista

### 5. Guardar Filtros de Búsqueda (Próximamente)
1. Aplicar filtros en lista de apps
2. Click en "Guardar Filtro"
3. Dar nombre al filtro
4. Reutilizar desde menú desplegable

---

## 📦 Dependencias Nuevas

Agregadas a `requirements.txt`:
```
reportlab==4.0.9     # Generación PDF
pandas==2.1.4        # Procesamiento datos
pillow==10.2.0       # Procesamiento imágenes
aiosmtplib==3.0.1    # Email async
aiofiles==23.2.1     # Archivos async
```

Instalar con:
```bash
pip install reportlab pandas pillow aiosmtplib aiofiles
```

---

## 🗄️ Migración de Base de Datos

Se agregaron dos nuevas tablas:
```bash
alembic revision --autogenerate -m "Add TestRunAttachment and SavedFilter tables"
alembic upgrade head
```

### Tablas Nuevas:

1. **test_run_attachments**
   - Almacena archivos adjuntos de tests
   - Relación: muchos adjuntos por test_run

2. **saved_filters**
   - Guarda filtros de búsqueda personalizados
   - Relación: muchos filtros por usuario

---

## 📁 Estructura de Archivos

```
qa_apps/
├── app/
│   ├── services/
│   │   ├── report_service.py       # ✨ Generación reportes Excel/PDF
│   │   ├── attachment_service.py   # ✨ Gestión archivos adjuntos
│   │   └── notification_service.py # ✨ Envío emails
│   ├── routes/
│   │   ├── reports.py              # ✨ Endpoints reportes
│   │   └── attachments.py          # ✨ Endpoints adjuntos
│   ├── templates/
│   │   └── dashboard_new.html      # ✨ Dashboard con gráficos
│   └── models.py                   # ✨ TestRunAttachment, SavedFilter
├── uploads/                        # ✨ Archivos adjuntos
├── alembic/versions/               # ✨ Nueva migración
└── .env.example                    # ✨ Configuración SMTP

✨ = Archivos nuevos/modificados
```

---

## 🔧 Configuración Adicional

### Gmail App Password
1. Ir a Google Account → Security
2. Activar "2-Step Verification"
3. Generar "App Password" para "Mail"
4. Usar ese password en `SMTP_PASSWORD`

### Outlook/Office365
```env
SMTP_HOST=smtp-mail.outlook.com
SMTP_PORT=587
```

### Yahoo Mail
```env
SMTP_HOST=smtp.mail.yahoo.com
SMTP_PORT=587
```

---

## 🎯 Próximos Pasos Recomendados

1. **UI para Adjuntos**: Agregar botón "Adjuntar" en formulario de test
2. **Vista Calendario**: Implementar calendario mensual con FullCalendar.js
3. **UI Filtros Guardados**: Menú desplegable de filtros personalizados
4. **Vista Audit Log**: Página con timeline de cambios
5. **Notificaciones In-App**: Alertas en navegador (WebSocket/SSE)
6. **Búsqueda Global**: Buscador con autocompletado en navbar
7. **Dashboard Personalizable**: Widgets arrastrables por usuario
8. **API Key Auth**: Autenticación para integraciones externas

---

## 🐛 Troubleshooting

### Error: "ModuleNotFoundError: No module named 'reportlab'"
```bash
pip install reportlab pandas pillow aiosmtplib aiofiles
```

### Error: "No such table: test_run_attachments"
```bash
alembic upgrade head
```

### Emails no se envían
1. Verificar `SMTP_ENABLED=true` en `.env`
2. Verificar credenciales SMTP
3. Para Gmail, usar App Password (no password regular)
4. Verificar logs: `[SMTP DISABLED]` o `[ERROR] Failed to send email`

### Archivos adjuntos no se guardan
1. Verificar que existe directorio `uploads/`
2. Verificar permisos de escritura
3. Verificar tamaño de archivo (<10MB)
4. Verificar extensión permitida

---

## 📚 Documentación API

### Dashboard Stats
```http
GET /api/dashboard/stats
Response: {
  "status_distribution": {"OK": 10, "FAIL": 2, "PENDING": 5},
  "tier_distribution": {"Essential": 8, "Important": 7, "Normal": 2},
  "lifecycle_distribution": {"Active": 15, "Deprecated": 2},
  "directory_distribution": {"AESA": 10, "PESOS": 7},
  "test_timeline": {"2026-01-15": 3, "2026-01-16": 5},
  "critical_due_apps": [...]
}
```

### Upload Attachment
```http
POST /api/test-runs/{test_run_id}/attachments
Content-Type: multipart/form-data

file: (binary)

Response: {
  "id": 1,
  "filename": "screenshot.png",
  "file_type": "image/png",
  "file_size": 245678,
  "uploaded_at": "2026-01-19T20:00:00"
}
```

### Export Reports
```http
GET /reports/apps/excel           → apps_report.xlsx
GET /reports/due-apps/excel       → due_apps_report.xlsx
GET /reports/apps/{id}/test-history/excel → app_X_test_history.xlsx
GET /reports/executive-summary/pdf → executive_summary.pdf
```

---

## ✅ Checklist de Implementación

- [x] Dashboard con Chart.js
- [x] Reportes Excel (openpyxl)
- [x] Reporte PDF (reportlab)
- [x] Servicio de notificaciones email
- [x] Modelo de archivos adjuntos
- [x] API de upload/download archivos
- [x] Modelo de filtros guardados
- [x] Migración base de datos
- [x] Documentación README
- [x] Configuración SMTP (.env.example)
- [x] Directorio uploads/
- [ ] UI para adjuntar archivos
- [ ] Vista calendario
- [ ] UI filtros guardados
- [ ] Vista audit log
- [ ] Tests unitarios

---

## 📞 Soporte

Para preguntas o problemas:
1. Revisar logs en consola
2. Verificar configuración en `.env`
3. Revisar documentación API
4. Contactar al equipo de desarrollo

---

**Versión**: 2.0.0  
**Fecha**: 19 de Enero 2026  
**Autor**: QA Control Team
