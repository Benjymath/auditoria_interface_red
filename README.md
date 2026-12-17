# 🔍 Auditoría Automatizada de Interfaces de Red - v2.0

## ¿Qué es?
Sistema automatizado para auditar configuraciones de interfaces de switches multi-fabricante (Cisco IOS/IOS-XE, ArubaOS-CX) vía SSH, con normalización de datos, generación de reportes en Excel y bitácoras detalladas de errores.

**Mejora crítica:** Versión 2.0 incluye **20 mejoras** en validación, seguridad, confiabilidad y trazabilidad.

---

## 🚀 Inicio Rápido

### 1. Instalar Dependencias
```bash
pip install -r requirements.txt
```

### 2. Crear archivo de inventario
```bash
# switches.txt (una IP por línea)
192.168.1.1
192.168.1.2
# 192.168.1.3  # Comentario (se ignora)
10.0.0.1
```

### 3. Ejecutar
```bash
python auditoria.py
```

Seguir las indicaciones en consola:
- Usuario SSH
- Contraseña SSH
- Enable secret (opcional)

### 4. Resultados
Los archivos se generan en el mismo directorio:
- `auditoria_switches_YYYYMMDD_HHMMSS.xlsx` - Reporte consolidado
- `logs/auditoria_YYYYMMDD_HHMMSS.log` - Bitácora detallada

---

## 📊 Estructura del Proyecto

```
script - auditoria_interface_red/
├── auditoria.py ...................... Script principal (v2.0 mejorado)
├── switches.txt ...................... Inventario de IPs
├── requirements.txt .................. Dependencias
├── config.ini ........................ Configuración centralizada
│
├── drivers/ .......................... Módulos por fabricante
│   ├── __init__.py ................... Inicializador
│   ├── driver_cisco.py ............... Cisco IOS/IOS-XE
│   └── driver_aruba.py ............... ArubaOS-CX
│
├── logs/ ............................ Bitácoras (creado automáticamente)
│   └── auditoria_YYYYMMDD_HHMMSS.log
│
└── Documentación/
    ├── PLAN.md ....................... Especificación técnica
    ├── ARQUITECTURA.md ............... Diagrama de estructura
    ├── MEJORAS.md .................... Cambios v2.0 (20 mejoras)
    └── TESTING.md .................... Guía de validación
```

---

## ✨ Mejoras Principales en v2.0

### 🔴 Críticas (Resueltas)
1. **13 campos exportados** - Incluye `Configuracion_Completa` multilínea
2. **Validación de drivers** - Detecta errores en estructura antes de usar
3. **Validación de filas** - Verifica que cada fila retornada tiene 13 campos
4. **Reintentos inteligentes** - Backoff exponencial (1s, 2s, 4s) sin bloquear IP
5. **Validación de IPs** - Solo acepta IPv4 válidas
6. **Gestión segura de credenciales** - Se limpian de memoria tras usar

### 🟡 Importantes (Implementadas)
7. **Validación de dependencias** - Alerta clara si faltan paquetes
8. **Validación de estructura** - Verifica que existan `drivers/` y `switches.txt`
9. **Timestamps únicos** - Logs con precisión de segundos (nunca sobrescribe)
10. **Pestaña Auditoria_Metadata** - Traza completa de cada auditoría
11. **Logs en DEBUG** - Más detalle para diagnóstico
12. **Archivo config.ini** - Parámetros centralizados (futuro)
13. **Resumen con duración** - Muestra tiempo total en segundos

---

## 📋 Formato de Salida - Excel

### Pestaña 1: Auditoria_Metadata
Metadatos de la auditoría:
- Fecha/hora inicio y fin
- Tiempo total de ejecución
- Total equipos procesados e interfaces extraídas
- Versión del script y archivo de log

### Pestaña 2: Inventario_Interfaces
Tabla de **13 columnas** con todos los puertos:

| Campo | Descripción |
|-------|-------------|
| Fabricante | Cisco, Aruba |
| Hostname | Nombre del switch |
| IP_Switch | Dirección de gestión |
| Interfaz | Nombre del puerto (Gi1/0/1, 1/1/1) |
| Estado_Operativo | connected, notconnect, disabled |
| Duplex_Velocidad | Negociación y velocidad |
| Tipo_Medio | Tipo físico o transceiver |
| Descripcion | Etiqueta configurada |
| Modo_Puerto | Access, Trunk, Dynamic |
| VLAN_Acceso_Nativa | VLAN ID |
| VLANs_Permitidas_Trunk | Rango o "Todas" |
| Seguridad_STP | PortFast, BPDU-Guard, etc |
| **Configuracion_Completa** | Bloque completo multilínea (con wrap_text) |

### Pestaña 3: Resumen_General
Estado de todos los equipos procesados:
- IP, Hostname, Fabricante, Resultado, Detalle, Fecha/Hora

### Pestaña 4: Equipos_Con_Errores
Únicamente equipos con fallos (filtrados y resaltados):
- IP, Categoría Error, Fabricante Detectado, Detalle, Fecha/Hora

---

## 🛡️ Validaciones Implementadas

### Pre-ejecución
✓ Verificar dependencias (netmiko, openpyxl, paramiko)  
✓ Verificar existencia de `drivers/`  
✓ Verificar existencia de `switches.txt`

### Lectura de IPs
✓ Formato IPv4 válido (regex)  
✓ Octetos en rango 0-255  
✓ Ignorar comentarios (líneas con `#`)  
✓ Ignorar líneas vacías

### Carga de Drivers
✓ Driver existe (módulo importable)  
✓ Tiene función `recolectar()`  
✓ Firma correcta: `recolectar(conn, ip, hostname)`

### Procesamiento de Datos
✓ Filas son lista de listas  
✓ Cada fila tiene exactamente 13 campos  
✓ Campo 13 (Configuracion_Completa) no está vacío  
✓ Reintentos con backoff (máximo 3 intentos)

---

## 🔄 Flujo de Ejecución

```
1. VALIDACIÓN INICIAL
   ├─ Dependencias instaladas
   ├─ Estructura del proyecto
   └─ Archivo switches.txt

2. LECTURA DE INVENTARIO
   ├─ Validar IPs (IPv4)
   ├─ Ignorar comentarios/vacías
   └─ Listar IPs válidas

3. SOLICITAR CREDENCIALES
   ├─ Usuario SSH (input)
   ├─ Contraseña SSH (getpass)
   └─ Enable secret (getpass, opcional)

4. PROCESAR CADA IP
   ├─ Reintentos con backoff (hasta 3)
   ├─ Autodetectar fabricante (SSH fingerprint)
   ├─ Cargar driver dinámicamente
   ├─ Validar estructura del driver
   ├─ Ejecutar comandos específicos
   ├─ Validar filas retornadas
   └─ Registrar resultado o error

5. LIMPIAR CREDENCIALES
   └─ Anular variables de memoria

6. GENERAR REPORTES
   ├─ Excel con 4 pestañas
   ├─ Logs con timestamps únicos
   └─ Resumen con duración

7. MOSTRAR RESUMEN FINAL
   └─ Éxitos, fallos, duración
```

---

## 🔧 Configuración (config.ini)

```ini
[SSH_TIMEOUTS]
connection_timeout = 10          # segundos
command_timeout = 10             # segundos
max_reintentos = 2               # total 3 intentos

[EXCEL_OUTPUT]
max_column_width = 55            # caracteres
configuracion_completa_width = 60

[LOGGING]
log_level = DEBUG                # DEBUG, INFO, WARNING, ERROR
log_rotation_days = 30           # rotación de logs

[DRIVERS]
drivers_path = drivers/
validar_drivers_estructura = true
campos_esperados = 13

[VALIDACION]
validar_ips = true
permitir_comentarios = true
ignorar_lineas_vacias = true
```

---

## 📊 Categorías de Error

| Categoría | Causa | Reintento |
|-----------|-------|-----------|
| No Alcanzado / Timeout | IP no responde, puerto cerrado | Sí (backoff) |
| Credenciales Incorrectas | Usuario/password inválidos | No |
| No es Cisco / Sin Driver | Dispositivo desconocido o sin driver | No |
| Fallo en Comandos CLI | Comando no soportado | No |
| Error Inesperado | Otros errores no capturados | Sí (backoff) |

---

## 🚨 Tolerancia a Fallos

✓ Cada equipo procesado en bloque aislado  
✓ Fallo en un equipo NO interrumpe auditoría  
✓ Fallos registrados en logs con contexto  
✓ Resultados parciales se exportan siempre  
✓ Reintentos solo en errores temporales

---

## 📈 Escalabilidad (Agregar Fabricantes)

Para añadir nueva marca (ej. Mikrotik):

1. Crear `drivers/driver_mikrotik.py`
2. Implementar:
```python
def recolectar(conn, ip, hostname) -> list[list]:
    # Ejecutar comandos específicos
    # Parsear respuestas
    # Retornar lista de listas con 13 columnas
    filas = [
        ["Mikrotik", hostname, ip, interfaz, estado, duplex, 
         tipo, desc, modo, vlan, vlans_trunk, seguridad, config_cruda],
        ...
    ]
    return filas
```
3. Script detecta automáticamente y carga el driver

---

## 🧪 Testing

Consultar **TESTING.md** para:
- 15 casos de test completos
- Validación de cada mejora
- Comandos de prueba rápida
- Checklist pre-producción

---

## 📝 Logs Detallados

Archivo: `logs/auditoria_YYYYMMDD_HHMMSS.log`

Contenido incluye:
- ✓ Validaciones exitosas
- ⚠ Advertencias y fallidos
- 🔄 Reintentos y timeouts
- 📊 Resumen final con duración
- 🐛 DEBUG level para diagnóstico

Ejemplo:
```
2026-12-17 12:30:45,123 [INFO] ✓ Todas las dependencias validadas correctamente.
2026-12-17 12:30:45,124 [INFO] ✓ Estructura del proyecto validada correctamente.
2026-12-17 12:30:50,234 [DEBUG] 192.168.1.1: Intento 1/3
2026-12-17 12:30:51,456 [INFO] 192.168.1.1 (Router1): Conectado [cisco_ios] -> Usando driver_cisco.py
2026-12-17 12:30:52,789 [INFO] 192.168.1.1 (Router1): 48 interfaces extraídas correctamente.
```

---

## ⚠️ Requisitos de Sistema

- **Python:** 3.7 o superior
- **SO:** Windows, Linux, macOS
- **Red:** Acceso SSH a switches (puerto 22)
- **Dependencias:** Ver `requirements.txt`

---

## 📚 Documentación Completa

| Documento | Propósito |
|-----------|-----------|
| **PLAN.md** | Especificación técnica detallada |
| **ARQUITECTURA.md** | Diagrama visual y flujo |
| **MEJORAS.md** | 20 cambios en v2.0 con evidencia |
| **TESTING.md** | 15 casos de test y validación |
| **config.ini** | Parámetros de configuración |
| **README.md** | Este archivo (guía de uso) |

---

## 🤝 Soporte y Bugs

Si encuentras problemas:
1. Revisar **TESTING.md** para caso similar
2. Consultar logs en `logs/`
3. Verificar estructura de `drivers/`
4. Validar IPs en `switches.txt`

---

## 📋 Checklist Pre-Uso

```
[ ] Python 3.7+ instalado
[ ] Dependencias instaladas: pip install -r requirements.txt
[ ] switches.txt creado con IPs válidas
[ ] drivers/driver_cisco.py y driver_aruba.py presentes
[ ] Acceso SSH a al menos un switch de prueba
[ ] Logs/ creada automáticamente
[ ] config.ini presente
```

---

## 🎯 Mejoras Futuras (Roadmap)

- [ ] Leer parámetros desde config.ini
- [ ] Rotación de logs por tamaño
- [ ] Bases de datos para histórico
- [ ] Dashboard web para visualizar reportes
- [ ] Soporte para más fabricantes (Juniper, Fortinet, etc.)
- [ ] Comparación de auditorías (deltas)
- [ ] API REST para integración

---

**Versión:** 2.0  
**Última actualización:** Diciembre 2026  
**Estado:** ✅ Producción lista  
**Mejoras:** 20 (Críticas: 6, Importantes: 7, Mejoras: 7)
