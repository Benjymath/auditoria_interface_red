# ⚡ INICIO RÁPIDO - 5 Minutos

## 1️⃣ INSTALAR DEPENDENCIAS (1 min)

```bash
pip install -r requirements.txt
```

Espera a que se instale. Debe mostrar:
```
Successfully installed netmiko openpyxl paramiko
```

---

## 2️⃣ CREAR ARCHIVO DE INVENTARIO (1 min)

Abre `switches.txt` y agrega tus IPs:

```txt
192.168.1.1
192.168.1.2
192.168.1.3
# 192.168.1.4   <- Comentario (se ignora)
10.0.0.1
```

**Reglas:**
- Una IP por línea
- Solo IPv4 válidas (ej: a.b.c.d donde a,b,c,d ∈ [0-255])
- Líneas vacías se ignoran
- Comentarios con `#` se ignoran

---

## 3️⃣ EJECUTAR AUDITORÍA (1 min)

```bash
python auditoria.py
```

Verá:
```
✓ Todas las dependencias validadas correctamente.
✓ Estructura del proyecto validada correctamente.

👤 Usuario SSH: tu_usuario
🔑 Contraseña SSH: ••••••••
🔐 Enable secret (Enter si no aplica): 

[1/5] Procesando 192.168.1.1...
[INFO] 192.168.1.1 (Router1): Conectado [cisco_ios] -> Usando driver_cisco.py
[INFO] 192.168.1.1 (Router1): 48 interfaces extraídas correctamente.

...
```

---

## 4️⃣ REVISAR RESULTADOS (1 min)

Se generan dos archivos:

### 📊 Excel Report
```
auditoria_switches_20261217_124715.xlsx
```

Abre con Excel y verá 4 pestañas:
1. **Auditoria_Metadata** - Metadatos de la ejecución
2. **Inventario_Interfaces** - 13 columnas con todos los puertos
3. **Resumen_General** - Estado de todos los equipos
4. **Equipos_Con_Errores** - Solo equipos con fallos

### 📝 Logs Detallados
```
logs/auditoria_20261217_124715.log
```

Contiene:
- ✓ Éxitos de conexión
- ⚠ Advertencias
- ✗ Errores con contexto
- 🔄 Reintentos y timeouts
- 📊 Resumen final con duración

---

## 🎯 VALIDACIÓN RÁPIDA

### ✅ Verificar 13 Columnas en Excel
Abre `Inventario_Interfaces`:
1. Fabricante
2. Hostname
3. IP_Switch
4. Interfaz
5. Estado_Operativo
6. Duplex_Velocidad
7. Tipo_Medio
8. Descripcion
9. Modo_Puerto
10. VLAN_Acceso_Nativa
11. VLANs_Permitidas_Trunk
12. Seguridad_STP
13. **Configuracion_Completa** ← Columna M (multilínea)

### ✅ Verificar Logs
```bash
# Windows
type logs\auditoria_*.log | find "RESUMEN FINAL"

# Linux/Mac
grep "RESUMEN FINAL" logs/auditoria_*.log
```

Debe mostrar:
```
RESUMEN FINAL DE AUDITORÍA (Total equipos evaluados: 5)
======================================================================
[✓] Exitosos (3): 192.168.1.1
[✗] No alcanzados / Timeout (1): 192.168.1.2
[✗] Credenciales incorrectas (0): Ninguno
[⚠] No es Cisco / Sin driver (0): Ninguno
[✗] Fallo en comandos / Otros (1): 192.168.1.3
Tiempo total de ejecución: 42.75 segundos
======================================================================
```

---

## 🔧 CONFIGURACIÓN OPCIONAL

Abre `config.ini` si quieres ajustar:

```ini
[SSH_TIMEOUTS]
connection_timeout = 10          # ← Cambiar si timeouts frecuentes
command_timeout = 10
max_reintentos = 2               # ← Máximo 3 intentos (default)

[EXCEL_OUTPUT]
max_column_width = 55            # ← Ancho máximo columnas
configuracion_completa_width = 60

[LOGGING]
log_level = DEBUG                # ← DEBUG, INFO, WARNING, ERROR
```

---

## ⚠️ SOLUCIÓN RÁPIDA DE PROBLEMAS

### ❌ "No se encontró 'switches.txt'"
**Solución:** Crea archivo `switches.txt` en el mismo directorio que `auditoria.py`

### ❌ "Faltan dependencias"
**Solución:** 
```bash
pip install -r requirements.txt
```

### ❌ "No existe la carpeta 'drivers'"
**Solución:** Verifica que `drivers/driver_cisco.py` y `driver_aruba.py` existen

### ❌ "No se pudo identificar el SO"
**Solución:** El switch no es Cisco ni Aruba. Revisa que:
- SSH está habilitado en el switch
- Credenciales son correctas
- El dispositivo es compatible

### ❌ "No se encontró 'drivers/driver_xxx.py'"
**Solución:** El fabricante no está soportado. Ahora soportados:
- ✅ Cisco IOS / IOS-XE
- ✅ ArubaOS-CX
- ⏳ Otros en desarrollo

### ❌ "Tiempo tomó demasiado (timeout)"
**Solución:** Aumentar en `config.ini`:
```ini
connection_timeout = 15  # de 10 a 15 segundos
```

---

## 📚 DOCUMENTACIÓN RÁPIDA

| Necesitas... | Lee... |
|-------------|--------|
| Instalar y usar | **README.md** |
| Entender flujo | **ARQUITECTURA.md** |
| Ver qué mejoró | **MEJORAS.md** |
| Validar con tests | **TESTING.md** |
| Verificar implementación | **VERIFICACION.md** |
| Resumen ejecutivo | **RESUMEN_EJECUTIVO.md** |

---

## 🎓 PRÓXIMOS PASOS

### Básico
1. ✅ Instalar y ejecutar una vez
2. ✅ Revisar Excel generado
3. ✅ Revisar logs

### Intermedio
1. ✅ Leer README.md completamente
2. ✅ Ajustar config.ini
3. ✅ Usar con 5-10 switches reales

### Avanzado
1. ✅ Leer ARQUITECTURA.md
2. ✅ Revisar código auditoria.py
3. ✅ Crear nuevo driver (si necesitas)
4. ✅ Ejecutar TESTING.md casos

---

## 💡 TIPS ÚTILES

### 🔐 Credenciales Seguras
- Se piden por consola (getpass), no se ven en pantalla
- Se almacenan solo en memoria, NO en archivos
- Se limpian automáticamente tras usar
- En logs NO aparecen credenciales

### ⚡ Acelerar Auditoría
- Usar IPs en archivo switches.txt en orden geografía
- Pueden estar en sub-redes diferentes
- El script procesa secuencialmente (una por una)

### 📊 Reutilizar Excel
- Cada ejecución genera archivo nuevo (timestamp único)
- Puedes comparar entre ejecuciones
- Columnas tienen autofiltro activo
- Wrap_text en Configuracion_Completa

### 🔍 Debugear Problemas
- Ver logs: `logs/auditoria_*.log`
- Usar nivel DEBUG (default en v2.0)
- Buscar palabra clave: ERROR, WARNING, Traceback

---

## 🚀 COMANDOS RÁPIDOS

```bash
# Instalar
pip install -r requirements.txt

# Ejecutar
python auditoria.py

# Ver logs (Windows)
type logs\auditoria_*.log

# Ver logs (Linux/Mac)
cat logs/auditoria_*.log

# Ver último log
ls -lt logs/ | head -1

# Buscar error en log
grep ERROR logs/auditoria_*.log

# Contar interfaces en Excel (requiere Excel abierto)
# En Excel: =COUNTA(A2:A999999) en Inventario_Interfaces
```

---

## 🎯 RESULTADO ESPERADO (5 min)

Después de ejecutar, tendrás:

✅ Archivo Excel con:
- ✓ Tabla de interfaces (13 columnas)
- ✓ Metadatos de auditoría
- ✓ Resumen de equipos
- ✓ Equipos con errores

✅ Archivo Log con:
- ✓ Validaciones completadas
- ✓ Equipos procesados
- ✓ Errores registrados
- ✓ Resumen final con duración

✅ Carpeta Logs:
- ✓ Archivo único por ejecución
- ✓ Nunca sobrescribe
- ✓ Timestamps con segundos

---

## ✨ ¡LISTO!

Ya puedes:
- 📊 Auditar switches automáticamente
- 📈 Generar reportes en Excel
- 📝 Registrar todo en logs
- 🔄 Ejecutar múltiples veces sin perder datos
- ⚙️ Personalizar con config.ini

---

**Versión:** 2.0  
**Tiempo:** ⚡ 5 minutos para empezar  
**Siguientes:** Leer README.md para profundidad

¡A auditar! 🚀
