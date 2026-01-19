# API Documentation

## Authentication Endpoints

### POST /auth/login
Login y obtener token de sesión

**Request:**
```json
{
  "username": "admin",
  "password": "admin123"
}
```

**Response:**
```json
{
  "message": "Login successful",
  "username": "admin",
  "role": "Admin"
}
```

### POST /auth/logout
Cerrar sesión

**Response:**
```json
{
  "message": "Logged out successfully"
}
```

### GET /auth/me
Obtener información del usuario actual

**Response:**
```json
{
  "username": "admin",
  "role": "Admin"
}
```

---

## Apps Endpoints

### GET /api/apps/
Listar aplicaciones con filtros

**Query Parameters:**
- `search`: string (buscar por nombre o path)
- `status`: AppStatus enum
- `tier`: ImportanceTier enum
- `lifecycle`: Lifecycle enum
- `directory_group`: DirectoryGroup enum
- `only_due`: boolean

**Response:** Array de AppResponse

### GET /api/apps/{app_id}
Obtener aplicación por ID

**Response:** AppResponse

### PATCH /api/apps/{app_id}
Actualizar aplicación (requiere Tester o Admin)

**Request:**
```json
{
  "name": "Nueva Aplicación",
  "importance_tier": "Essential",
  "status": "OK",
  "notes": "Notas actualizadas"
}
```

**Response:** AppResponse

### GET /api/apps/{app_id}/test-runs
Listar test runs de una aplicación

**Response:** Array de TestRunResponse

### POST /api/apps/{app_id}/test-runs
Crear test run (requiere Tester o Admin)

**Request:**
```json
{
  "app_id": 1,
  "result": "OK",
  "environment": "Production",
  "detail": "Todas las funcionalidades probadas exitosamente",
  "evidence": "https://server/evidence/test123.pdf",
  "kb_version": "v2.1.0"
}
```

**Response:** TestRunResponse

---

## Scan Endpoints

### POST /api/scan/
Ejecutar escaneo de directorios (requiere Admin)

**Request:**
```json
{
  "directories": ["AESA", "PESOS"]
}
```

**Response:**
```json
{
  "created": 5,
  "updated": 2,
  "retired": 1,
  "reactivated": 0,
  "errors": []
}
```

---

## Users Endpoints

### GET /api/users/
Listar todos los usuarios (requiere Admin)

**Response:** Array de UserResponse

### POST /api/users/
Crear usuario (requiere Admin)

**Request:**
```json
{
  "username": "newuser",
  "password": "password123",
  "role": "Tester"
}
```

**Response:** UserResponse

### DELETE /api/users/{user_id}
Eliminar usuario (requiere Admin)

**Response:** 204 No Content

---

## Web Routes (Templates)

### GET /
Dashboard (requiere autenticación)

### GET /login
Página de login

### GET /apps
Lista de aplicaciones con filtros

### GET /apps/{app_id}
Detalle de aplicación

### GET /scan
Página de escaneo (requiere Admin)

### GET /users
Gestión de usuarios (requiere Admin)

### GET /export/apps
Exportar todas las aplicaciones a CSV

### GET /export/due
Exportar aplicaciones due a CSV

---

## Enums

### AppStatus
- `Pending`: Pendiente de validación inicial
- `OK`: Validado correctamente
- `FAIL`: Validación fallida
- `Blocked`: Bloqueado (no se puede validar)

### Lifecycle
- `Active`: Activo en uso
- `Deprecated`: Deprecado pero aún en uso
- `Retired`: Retirado del repositorio
- `Archived`: Archivado

### ImportanceTier
- `Essential`: Crítico
- `Important`: Importante
- `Normal`: Normal

### DirectoryGroup
- `AESA`: Directorio AESA
- `PESOS`: Directorio PESOS

### UserRole
- `Admin`: Administrador (todos los permisos)
- `Tester`: Tester (crear test runs, editar apps)
- `Viewer`: Visualizador (solo lectura)

### TestResult
- `OK`: Prueba exitosa
- `FAIL`: Prueba fallida
- `Blocked`: Prueba bloqueada

---

## Schemas

### AppResponse
```json
{
  "id": 1,
  "name": "Mi Aplicación",
  "path": "C:\\Apps\\MiApp",
  "directory_group": "AESA",
  "importance_tier": "Essential",
  "status": "OK",
  "lifecycle": "Active",
  "license_required": true,
  "license_notes": "Requiere licencia corporativa",
  "kb_link": "https://kb.company.com/app123",
  "notes": "Notas adicionales",
  "last_tested_at": "2026-01-15",
  "revalidate_every_days": 60,
  "next_due_at": "2026-03-16",
  "retired_at": null,
  "retired_reason": null,
  "retired_detail": null,
  "replacement_app_id": null,
  "created_at": "2026-01-01T10:00:00",
  "updated_at": "2026-01-15T14:30:00"
}
```

### TestRunResponse
```json
{
  "id": 1,
  "app_id": 1,
  "tested_at": "2026-01-15T14:30:00",
  "tester": "admin",
  "environment": "Production",
  "result": "OK",
  "detail": "Todas las funcionalidades validadas correctamente",
  "evidence": "https://server/evidence/test123.pdf",
  "kb_version": "v2.1.0"
}
```

### UserResponse
```json
{
  "id": 1,
  "username": "admin",
  "role": "Admin",
  "created_at": "2026-01-01T10:00:00"
}
```

---

## Error Responses

### 401 Unauthorized
```json
{
  "detail": "Not authenticated"
}
```

### 403 Forbidden
```json
{
  "detail": "Admin role required"
}
```

### 404 Not Found
```json
{
  "detail": "App not found"
}
```

### 400 Bad Request
```json
{
  "detail": "Username already exists"
}
```

---

## Authentication

La API usa cookies de sesión para autenticación:
- Cookie name: `session_token`
- HttpOnly: true
- Max age: 7 días
- SameSite: lax

Para autenticar requests:
1. POST a `/auth/login` con credenciales
2. El servidor responde con cookie `session_token`
3. Incluye la cookie en requests subsecuentes
4. POST a `/auth/logout` para cerrar sesión
