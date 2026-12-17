# 🧪 GUÍA DE TESTING - Auditoría v2.0

## Validación de Estructura del Código

### Test 1: Validación de Dependencias
**Objetivo:** Verificar que el mensaje de error es claro cuando faltan paquetes.

```bash
# Crear un entorno virtual limpio
python -m venv test_venv
test_venv\Scripts\activate

# Intentar ejecutar sin instalar dependencias
python auditoria.py

# Esperado:
# ❌ Error: Faltan las siguientes dependencias: netmiko
#    Instala con: pip install -r requirements.txt
```

---

### Test 2: Validación de Estructura del Proyecto
**Objetivo:** Verificar que se detectan problemas de estructura.

```bash
# Crear carpeta de trabajo sin drivers/
mkdir test_proyecto
cd test_proyecto
python ..\auditoria.py

# Esperado:
# ❌ Error: No existe la carpeta 'drivers'
```

```bash
# Crear drivers/ pero sin switches.txt
mkdir drivers
python ..\auditoria.py

# Esperado:
# ❌ Error: No existe 'switches.txt'
#    Crea el archivo con una IP por línea.
```

---

### Test 3: Validación de IPs en switches.txt
**Objetivo:** Verificar que solo se aceptan IPs válidas.

```bash
# Crear switches.txt con:
echo 192.168.1.1 > switches.txt
echo # comentario >> switches.txt
echo 999.999.999.999 >> switches.txt
echo 10.0.0.1 >> switches.txt
echo 192.168.999.1 >> switches.txt

# Ejecutar (sin credenciales reales)
# Esperado en logs:
# ✓ 192.168.1.1 válida
# [DEBUG] IP válida: 192.168.1.1
# [WARNING] IP inválida ignorada: '999.999.999.999' contiene octetos fuera de rango
# [DEBUG] IP válida: 10.0.0.1
# [WARNING] IP inválida ignorada: '192.168.999.1' contiene octetos fuera de rango
# Se procesarán 2 IPs
```

---

### Test 4: Validación de Drivers
**Objetivo:** Verificar que se detecta un driver incompleto.

```bash
# Crear drivers/driver_test.py incompleto:
cat > drivers/driver_test.py << 'EOF'
# Driver sin función recolectar
def otra_funcion():
    pass
EOF

# En auditoria.py, forzar SSHDetect a retornar "test_ios"
# Esperado en logs:
# [ERROR] Error en validación de driver: Driver 'test' no tiene función 'recolectar()'.
# Debe implementar: def recolectar(conn, ip, hostname) -> list[list]
```

---

### Test 5: Validación de Firma de Función en Driver
**Objetivo:** Verificar que se valida la firma de recolectar().

```bash
# Crear drivers/driver_malformado.py:
cat > drivers/driver_malformado.py << 'EOF'
def recolectar(arg1, arg2):  # Falta 'conn' o tienen nombre diferente
    return []
EOF

# Esperado en logs:
# [ERROR] Error en validación de driver: Driver 'malformado': 
# función recolectar() tiene parámetros ['arg1', 'arg2'], 
# se esperaba ['conn', 'ip', 'hostname']
```

---

### Test 6: Validación de Número de Campos en Filas
**Objetivo:** Verificar que se detecta si un driver retorna menos de 13 campos.

```bash
# Crear drivers/driver_incompleto.py:
cat > drivers/driver_incompleto.py << 'EOF'
def recolectar(conn, ip, hostname):
    return [
        ["Cisco", "Router1", "192.168.1.1", "Gi1/0/1", "connected"]
        # Solo 5 campos, falta 8
    ]
EOF

# Esperado en logs:
# [ERROR] Driver 'incompleto' retornó fila 0 con 5 campos, se esperaban 13.
# Verifica que el último campo es 'Configuracion_Completa' (multilínea)
```

---

### Test 7: Campo 13 Vacío
**Objetivo:** Verificar que se detecta cuando Configuracion_Completa está vacío.

```bash
# Crear drivers/driver_vacio13.py:
cat > drivers/driver_vacio13.py << 'EOF'
def recolectar(conn, ip, hostname):
    return [
        ["Cisco", "Router1", "192.168.1.1", "Gi1/0/1", "connected", 
         "a-full/1000", "10/100/1000BaseTX", "Puerto 1", 
         "Access", "10", "-", "-", ""]  # Campo 13 vacío
    ]
EOF

# Esperado en logs:
# [WARNING] 192.168.1.1: Interfaz Gi1/0/1: Campo 'Configuracion_Completa' vacío
```

---

### Test 8: Reintentos con Backoff
**Objetivo:** Verificar que los reintentos funcionan correctamente.

```bash
# Usar una IP que sea inalcanzable pero que el sistema intente 3 veces
# En switches.txt: 192.0.2.1 (TEST-NET-1, garantizado inalcanzable)

# Ejecutar y medir tiempo
time python auditoria.py
# Esperado:
# [DEBUG] 192.0.2.1: Intento 1/3
# [WARNING] 192.0.2.1: Error en intento 1, reintentando en 1s...
# [DEBUG] 192.0.2.1: Intento 2/3
# [WARNING] 192.0.2.1: Error en intento 2, reintentando en 2s...
# [DEBUG] 192.0.2.1: Intento 3/3
# [ERROR] 192.0.2.1: Equipo no responde (Timeout / Inalcanzable)

# Tiempo aproximado: 1 + 2 + 10 (timeout) = ~13 segundos
```

---

### Test 9: Limpieza de Credenciales
**Objetivo:** Verificar que las credenciales se limpian (es más teórico).

```bash
# En el código, verificar que:
# 1. Se pide usuario, password, secret con getpass()
# 2. Se pasan a procesar_equipo()
# 3. Al final se llama limpiar_credenciales()
# 4. Las variables se anulan

# Colocar breakpoint en Python después de limpiar_credenciales:
# import pdb; pdb.set_trace()
# Verificar que usuario, password, secret son None
```

---

### Test 10: Generación de Excel con 13 Columnas
**Objetivo:** Verificar que el Excel tiene exactamente 13 columnas de datos.

```bash
# Con un switch simulado (o real si disponible):
python auditoria.py

# Abrir auditoria_switches_YYYYMMDD_HHMMSS.xlsx
# Pestaña "Inventario_Interfaces":
# 1. Fabricante
# 2. Hostname
# 3. IP_Switch
# 4. Interfaz
# 5. Estado_Operativo
# 6. Duplex_Velocidad
# 7. Tipo_Medio
# 8. Descripcion
# 9. Modo_Puerto
# 10. VLAN_Acceso_Nativa
# 11. VLANs_Permitidas_Trunk
# 12. Seguridad_STP
# 13. Configuracion_Completa (multilínea, wrap_text habilitado)

# Verificar que columna M tiene contenido multilínea de configuración
```

---

### Test 11: Pestaña Auditoria_Metadata
**Objetivo:** Verificar que la primera pestaña contiene metadatos.

```bash
# Abrir auditoria_switches_YYYYMMDD_HHMMSS.xlsx
# Pestaña 1 "Auditoria_Metadata" debe tener:
# - Fecha/Hora Inicio: 2026-12-17 12:30:45
# - Fecha/Hora Fin: 2026-12-17 12:35:20
# - Tiempo Total (segundos): 275.50
# - Total Equipos Procesados: 5
# - Equipos Exitosos: 3
# - Total Interfaces Recolectadas: 48
# - Versión Script: 2.0 (Mejorada)
# - Log Archivo: auditoria_20261217_123045.log
```

---

### Test 12: Timestamps en Logs
**Objetivo:** Verificar que los timestamps tienen precisión de segundos.

```bash
# Ejecutar varias veces en el mismo minuto
python auditoria.py  # 1
python auditoria.py  # 2
python auditoria.py  # 3

# Verificar en logs/:
# auditoria_20261217_123045.log
# auditoria_20261217_123046.log
# auditoria_20261217_123047.log

# Cada archivo debe ser único (nunca sobrescribe)
```

---

### Test 13: Resumen con Tiempo Total
**Objetivo:** Verificar que el resumen muestra duración.

```bash
# Esperado en consola/log:
# ======================================================================
# RESUMEN FINAL DE AUDITORÍA (Total equipos evaluados: 3)
# ======================================================================
# [✓] Exitosos (1): 192.168.1.1
# [✗] No alcanzados / Timeout (1): 192.168.1.2
# [✗] Credenciales incorrectas (0): Ninguno
# [⚠] No es Cisco / Sin driver (0): Ninguno
# [✗] Fallo en comandos / Otros (1): 192.168.1.3
# Tiempo total de ejecución: 42.75 segundos
# ======================================================================
```

---

### Test 14: Interrupt Graceful (Ctrl+C)
**Objetivo:** Verificar que Ctrl+C no genera error feo.

```bash
# Iniciar auditoría
python auditoria.py

# Presionar Ctrl+C durante ejecución
# Esperado:
# ^C
# [WARNING] ⚠ Auditoría interrumpida por el usuario
# (Fin limpio sin traceback)
```

---

### Test 15: Archivo config.ini
**Objetivo:** Verificar que el archivo de configuración está disponible.

```bash
# Verificar que existe:
ls -la config.ini

# Contenido debe tener:
# [SSH_TIMEOUTS]
# [EXCEL_OUTPUT]
# [LOGGING]
# [DRIVERS]
# [VALIDACION]

# Verificar que se puede leer:
grep "max_reintentos" config.ini
# Debe mostrar: max_reintentos = 2
```

---

## 📊 MATRIZ DE VALIDACIÓN

| Test # | Escenario | Expectativa | Estado |
|--------|-----------|-------------|--------|
| 1 | Dependencias faltantes | Mensaje claro + exit | ✓ Validar |
| 2 | Estructura incompleta | Detecta falta de carpetas | ✓ Validar |
| 3 | IPs inválidas | Ignora con warning | ✓ Validar |
| 4 | Driver sin función | Error con contexto | ✓ Validar |
| 5 | Firma incorrecta | Error con parámetros esperados | ✓ Validar |
| 6 | Menos de 13 campos | Error con número exacto | ✓ Validar |
| 7 | Campo 13 vacío | Warning pero continúa | ✓ Validar |
| 8 | Reintentos timeout | 1s, 2s, 4s entre intentos | ✓ Validar |
| 9 | Credenciales en memoria | Limpiadas al finalizar | ✓ Validar |
| 10 | Excel 13 columnas | Todas presentes en Excel | ✓ Validar |
| 11 | Metadata en Excel | Pestaña 1 con info auditoría | ✓ Validar |
| 12 | Timestamps únicos | Nunca sobrescribe logs | ✓ Validar |
| 13 | Resumen duración | Muestra segundos totales | ✓ Validar |
| 14 | Interrupt limpio | Ctrl+C sin traceback | ✓ Validar |
| 15 | config.ini existe | Archivo disponible | ✓ Validar |

---

## 🚀 COMANDOS DE TESTING RÁPIDO

```bash
# Test integral (requiere switch real o simulado)
python auditoria.py

# Test de validación de IPs solamente
# (Crear switches.txt y presionar Ctrl+C en credenciales)
python auditoria.py

# Test de logs en DEBUG
# (Ver logs/ con más detalle)
tail -f logs/auditoria_*.log

# Test de múltiples ejecuciones
for i in {1..3}; do python auditoria.py; done
# Verificar que se crean 3 archivos log diferentes
```

---

## ✅ CHECKLIST DE VALIDACIÓN PRE-PRODUCCIÓN

```
[ ] Dependencias se validan correctamente
[ ] Estructura del proyecto se valida correctamente
[ ] IPs inválidas se ignoran con warning
[ ] Drivers se validan al cargar
[ ] Filas se validan antes de exportar
[ ] Excel tiene exactamente 13 columnas de datos
[ ] Columna 13 (Configuracion_Completa) está presente
[ ] Pestaña Auditoria_Metadata se genera correctamente
[ ] Timestamps en logs son únicos (segundos)
[ ] Resumen muestra tiempo total en segundos
[ ] Logs están en DEBUG level
[ ] Reintentos funcionan con backoff exponencial
[ ] Ctrl+C interrumpe gracefully
[ ] Credenciales se limpian de memoria
[ ] config.ini está presente y correctamente formateado
```

---

**Versión:** 2.0  
**Fecha:** Diciembre 2026  
**Próximo:** Ejecutar tests 1-15 antes de usar en producción
