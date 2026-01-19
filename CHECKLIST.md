# Post-Installation Checklist

Use esta lista para verificar que todo esté funcionando correctamente después de la instalación.

---

## ✅ Checklist de Instalación

### 1. Entorno Python
- [ ] Python 3.11+ instalado
- [ ] Entorno virtual creado (`venv/` existe)
- [ ] Entorno virtual activado (ver `(venv)` en terminal)
- [ ] Dependencias instaladas (`pip list` muestra paquetes)

### 2. Configuración
- [ ] Archivo `.env` existe
- [ ] `DIR_AESA` configurado con ruta correcta
- [ ] `DIR_PESOS` configurado con ruta correcta
- [ ] `SECRET_KEY` cambiado (si producción)
- [ ] Las rutas configuradas existen y son accesibles

### 3. Base de Datos
- [ ] Archivo `qa_control.db` existe
- [ ] Migraciones ejecutadas (`alembic upgrade head`)
- [ ] Usuario admin creado
- [ ] Puedes ver tablas en la DB

### 4. Aplicación
- [ ] Aplicación inicia sin errores (`python main.py`)
- [ ] Servidor escucha en puerto 8000
- [ ] No hay errores en terminal

### 5. Acceso Web
- [ ] Puedes abrir http://localhost:8000
- [ ] Página de login se carga correctamente
- [ ] Puedes hacer login con `admin` / `admin123`
- [ ] Dashboard se muestra correctamente

---

## ✅ Checklist de Funcionalidad

### Autenticación
- [ ] Login funciona
- [ ] Logout funciona
- [ ] Session persiste al recargar página
- [ ] Session expira después del tiempo configurado

### Dashboard
- [ ] Muestra estadísticas (Total, Due, Pending, etc.)
- [ ] Lista de apps due se carga
- [ ] Enlaces funcionan

### Aplicaciones
- [ ] Lista de aplicaciones se carga
- [ ] Filtros funcionan (búsqueda, status, tier, etc.)
- [ ] "Solo Due" funciona
- [ ] Paginación/scroll funciona

### Detalle de Aplicación
- [ ] Puedes ver detalle de una app
- [ ] Información se muestra correctamente
- [ ] Formulario de test run visible (si eres Tester/Admin)
- [ ] Historial de test runs se muestra

### Test Runs (Tester/Admin)
- [ ] Puedes crear test run
- [ ] Estado de app se actualiza
- [ ] `last_tested_at` se actualiza
- [ ] `next_due_at` se calcula correctamente
- [ ] Test run aparece en historial

### Escaneo (Admin)
- [ ] Página de escaneo accesible
- [ ] Puedes ejecutar escaneo
- [ ] Resultados se muestran (created, updated, retired, reactivated)
- [ ] Nuevas apps aparecen en lista
- [ ] Apps retiradas se marcan correctamente

### Usuarios (Admin)
- [ ] Lista de usuarios se muestra
- [ ] Puedes crear nuevo usuario
- [ ] Nuevo usuario puede hacer login
- [ ] Puedes eliminar usuario (excepto a ti mismo)
- [ ] Roles funcionan correctamente

### Exportación
- [ ] "Exportar Apps" descarga CSV
- [ ] "Exportar Due" descarga CSV
- [ ] CSVs contienen datos correctos
- [ ] CSVs se pueden abrir en Excel

---

## ✅ Checklist de Seguridad

### Producción (si aplica)
- [ ] `SECRET_KEY` cambiado a valor aleatorio
- [ ] Contraseña admin cambiada
- [ ] `DEBUG=False` en `.env`
- [ ] Puerto no expuesto públicamente (o detrás de proxy)
- [ ] HTTPS configurado (si aplica)
- [ ] Backups configurados

### Permisos
- [ ] Viewer solo puede ver
- [ ] Tester puede crear test runs
- [ ] Admin puede todo
- [ ] No puedes acceder sin login

---

## ✅ Checklist de Tests

### Tests Unitarios
- [ ] `pytest` ejecuta sin errores
- [ ] Todos los tests pasan (24+)
- [ ] No hay warnings críticos

### Tests Manuales
- [ ] Crear app manualmente
- [ ] Actualizar app
- [ ] Crear test run
- [ ] Escanear directorio
- [ ] Crear usuario
- [ ] Cambiar roles
- [ ] Exportar datos

---

## ✅ Checklist de Rendimiento

- [ ] Dashboard carga en <2 segundos
- [ ] Lista de apps carga en <3 segundos
- [ ] Filtros responden instantáneamente
- [ ] Escaneo completa en tiempo razonable
- [ ] No hay memory leaks (memoria estable)

---

## ✅ Checklist de Datos

### Directorios
- [ ] Ruta AESA configurada y accesible
- [ ] Ruta PESOS configurada y accesible
- [ ] Escaneo encuentra apps en ambos directorios
- [ ] Apps tienen `directory_group` correcto

### Estados
- [ ] Apps nuevas tienen `status=Pending`
- [ ] Apps nuevas tienen `lifecycle=Active`
- [ ] Test run actualiza estado correctamente
- [ ] Due date se calcula correctamente

### Ciclo de Vida
- [ ] Apps no encontradas se marcan `Retired`
- [ ] Apps que reaparecen se marcan `Active`
- [ ] `retired_at` y `retired_reason` se guardan
- [ ] Apps retired no aparecen en due list

---

## 🔧 Si Algo Falla

### 1. Revisa Terminal
```
¿Hay errores en rojo?
¿Qué dice el error?
```

### 2. Revisa Browser Console
```
F12 -> Console
¿Hay errores JavaScript?
```

### 3. Verifica Base de Datos
```powershell
# Abrir DB con SQLite Browser o similar
# Verificar que existen tablas: users, apps, test_runs, audit_log
```

### 4. Verifica Permisos
```powershell
# ¿Puedes acceder a las rutas configuradas?
dir "C:\Tu\Ruta\AESA"
dir "C:\Tu\Ruta\PESOS"
```

### 5. Reinicia Todo
```powershell
# Ctrl+C para detener servidor
# Reiniciar
python main.py
```

### 6. Consulta Documentación
- [README.md](README.md) - Documentación completa
- [INSTALLATION.md](INSTALLATION.md) - Guía de instalación
- [QUICK_START.md](QUICK_START.md) - Inicio rápido
- [API_DOCS.md](API_DOCS.md) - API reference

---

## 📊 Métricas de Éxito

### Instalación Exitosa
```
✅ Aplicación inicia sin errores
✅ Login funciona
✅ Dashboard muestra datos
✅ Tests pasan
```

### Funcionalidad Completa
```
✅ Puedes crear test runs
✅ Escaneo funciona
✅ Exportación funciona
✅ Usuarios y roles funcionan
```

### Listo para Producción
```
✅ SECRET_KEY cambiado
✅ Password admin cambiado
✅ Rutas correctamente configuradas
✅ Backups configurados
```

---

## 🎉 ¡Todo Listo!

Si todos los checks están ✅, ¡tu sistema está listo para usar!

### Próximos Pasos:
1. Ejecuta primer escaneo para importar apps
2. Configura revalidación de apps críticas
3. Crea usuarios para tu equipo
4. Comienza a validar aplicaciones

---

## 📝 Notas

### Fecha de Instalación
```
Fecha: _______________
Instalado por: _______________
```

### Configuración
```
DIR_AESA: _______________
DIR_PESOS: _______________
Puerto: _______________
```

### Problemas Encontrados
```
_________________________________
_________________________________
_________________________________
```

### Soluciones Aplicadas
```
_________________________________
_________________________________
_________________________________
```

---

**Checklist completado:** [ ] Sí  [ ] No

**Sistema funcionando correctamente:** [ ] Sí  [ ] No

**Listo para uso:** [ ] Sí  [ ] No
