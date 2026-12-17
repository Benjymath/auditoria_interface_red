---
# SETUP DE CREDENCIALES: python auditoria.py -setup

## 🎯 Propósito

Genera automáticamente el archivo `credenciales.yaml` desde las IPs listadas en `switches.txt`.

**Uso ideal:** Primera vez que configuras el proyecto, antes de ejecutar la auditoría.

---

## 🚀 Cómo Usar

### Opción 1: Flag `-setup` (recomendado)
```bash
python auditoria.py -setup
```

### Opción 2: Flag `-users` (alias)
```bash
python auditoria.py -users
```

### Opción 3: Flag `-init` (alias)
```bash
python auditoria.py -init
```

---

## 📋 Flujo de Ejecución

```
Ejecutar: python auditoria.py -setup
    ↓
¿Existe credenciales.yaml?
    ├─ NO → Crear nuevo
    ├─ SÍ pero vacío → Sobrescribir
    └─ SÍ y con contenido → Pedir confirmación
    ↓
Leer IPs desde switches.txt
    ↓
Generar estructura YAML con:
  - Credenciales SSH (usuario/password)
  - Lista de todos los switches con IPs
  - Comentarios para credenciales diferentes por equipo
  - Configuración de logging y Excel
    ↓
Guardar credenciales.yaml
    ↓
Mostrar instrucciones:
  1. Editar credenciales.yaml
  2. Cambiar usuario/password
  3. Ejecutar: python auditoria.py
    ↓
Cerrar programa (SIN ejecutar auditoría)
```

---

## 📂 Archivo Generado

El archivo `credenciales.yaml` generado contiene:

### 1. Credenciales SSH (por defecto)
```yaml
ssh:
  username: "admin"              # CAMBIAR: Tu usuario SSH real
  password: "password123"         # CAMBIAR: Tu contraseña SSH real
  port: 22                        # Puerto SSH
  timeout: 10                     # Timeout en segundos
```

### 2. Enable Secret (opcional)
```yaml
enable:
  secret: ""                      # Dejar vacío si es igual a password
```

### 3. Lista de Switches (desde switches.txt)
```yaml
switches:
  - ip: "10.91.140.1"
    hostname: "SWITCH-01"
    type: "cisco_ios"
    enabled: true
    # username: "usuario_especifico"  # Descomentar si es diferente
    # password: "contraseña_especifica" # Descomentar si es diferente
  
  - ip: "10.91.140.2"
    hostname: "SWITCH-02"
    type: "aruba_arubaos"
    enabled: true
    # username: "usuario_especifico"  # Descomentar si es diferente
    # password: "contraseña_especifica" # Descomentar si es diferente
```

---

## 🔧 Uso Paso a Paso

### Paso 1: Verificar switches.txt
Asegúrate que el archivo `switches.txt` tiene todas las IPs correctas:
```
10.91.140.1
10.91.140.2
10.91.140.3
...
```

### Paso 2: Ejecutar setup
```bash
$ python auditoria.py -setup

======================================================================
SETUP: Generador de credenciales.yaml desde switches.txt
======================================================================
✓ Archivo no existe, se creará nuevo
Leyendo IPs desde switches.txt...
✓ Se encontraron 12 IPs:
  • 10.91.140.1
  • 10.91.140.2
  ...

Generando estructura YAML...
✓ Archivo credenciales.yaml creado/actualizado correctamente

PRÓXIMOS PASOS:
1. Editar: credenciales.yaml
2. Ejecutar auditoría: python auditoria.py
======================================================================
```

### Paso 3: Editar credenciales.yaml
Abre el archivo y cambia:
```yaml
ssh:
  username: "tu_usuario_real"      # ← Cambiar aquí
  password: "tu_contraseña_real"   # ← Cambiar aquí
```

### Paso 4: Ejecutar auditoría
```bash
$ python auditoria.py
```

---

## 💡 Credenciales Diferentes por Equipo

Si algún switch tiene credenciales diferentes:

**Archivo generado (inicial):**
```yaml
  - ip: "10.91.140.5"
    hostname: "SWITCH-05"
    type: "cisco_ios"
    enabled: true
    # username: "usuario_especifico"
    # password: "contraseña_especifica"
```

**Editar y descomentar para ese switch:**
```yaml
  - ip: "10.91.140.5"
    hostname: "SWITCH-05"
    type: "cisco_ios"
    enabled: true
    username: "operator"           # Solo para este switch
    password: "pass_operator"      # Solo para este switch
```

**Resultado:** Se usará `operator` / `pass_operator` para 10.91.140.5, y `admin` / `password123` para los demás.

---

## ⚠️ Casos Especiales

### Archivo ya existe y tiene contenido
```
⚠️  ADVERTENCIA: credenciales.yaml ya existe y tiene contenido
   Archivo: credenciales.yaml
   Tamaño: 2500 bytes

¿Deseas sobrescribir el archivo existente? (s/n):
```

**Opciones:**
- `s` → Sobrescribe el archivo existente
- `n` → Cancela la operación, archivo no se modifica

### Archivo existe pero está vacío
Se sobrescribe automáticamente sin pedir confirmación.

### switches.txt no existe
```
❌ Error: No se encontraron IPs válidas en switches.txt
```
Asegúrate que `switches.txt` existe en el directorio del proyecto.

---

## 📝 Contenido Completo del Archivo Generado

```yaml
---
# Configuración de Auditoría de Interfaces de Red
# GENERADO AUTOMÁTICAMENTE POR: python auditoria.py -setup
# INSTRUCCIONES:
# 1. Editar las credenciales SSH por defecto abajo
# 2. Si algunos equipos tienen credenciales diferentes, agregar username/password
# 3. Guardar este archivo
# 4. Ejecutar: python auditoria.py

# ============================================================================
# CREDENCIALES POR DEFECTO (aplica a todos los switches)
# ============================================================================
ssh:
  username: "admin"              # CAMBIAR: Tu usuario SSH real
  password: "password123"         # CAMBIAR: Tu contraseña SSH real
  port: 22                        # Puerto SSH (normalmente 22)
  timeout: 10                     # Timeout en segundos

# Enable secret (si es necesario)
enable:
  secret: ""                      # Dejar vacío si es igual a password

# ============================================================================
# LISTA DE SWITCHES A AUDITAR
# ============================================================================
# Si un switch tiene credenciales diferentes, descomentar y editar:
#   username: "usuario_especifico"
#   password: "contraseña_especifica"

switches:
  - ip: "10.91.140.1"
    hostname: "SWITCH-01"
    type: "cisco_ios"
    enabled: true
    # username: "usuario_especifico"  # Descomentar si es diferente
    # password: "contraseña_especifica" # Descomentar si es diferente
  ... (más switches)

# ============================================================================
# CONFIGURACIÓN DE LOGGING
# ============================================================================
logging:
  level: "INFO"
  directory: "logs"
  format: "%(asctime)s [%(levelname)s] %(message)s"

# ============================================================================
# CONFIGURACIÓN DE EXCEL
# ============================================================================
excel:
  output_directory: "resultados"
  columns: 13
  timestamp_format: "%Y%m%d_%H%M%S"
```

---

## 🔄 Comparativa: Flujo Anterior vs Nuevo

### Anterior (sin -setup)
```
1. Copiar credenciales.example.yaml a credenciales.yaml
2. Editar manualmente hostname, IP, type para cada switch
3. Cambiar usuario/contraseña
4. Ejecutar: python auditoria.py
```

### Nuevo (con -setup)
```
1. Ejecutar: python auditoria.py -setup
   (genera automáticamente credenciales.yaml desde switches.txt)
2. Editar solo usuario/contraseña (IPs ya están!!)
3. Ejecutar: python auditoria.py
```

**Ventaja:** Mucho más rápido, menos errores manuales

---

## 🎯 Casos de Uso

### Caso 1: Primer Setup
```bash
# Proyecto nuevo, no existe credenciales.yaml
$ python auditoria.py -setup
# Genera archivo con todas las IPs de switches.txt
# Editas el usuario/contraseña
# Ejecutas: python auditoria.py
```

### Caso 2: Agregar nuevos switches
```bash
# Agregaste IPs a switches.txt
$ python auditoria.py -setup
# Pide confirmación (el archivo ya existe)
# Responde: s
# Regenera con las nuevas IPs
# Editas lo necesario
# Ejecutas: python auditoria.py
```

### Caso 3: Verificar estructura
```bash
# Quieres ver qué estructura YAML se generaría
$ python auditoria.py -setup
# Mira el output sin ejecutar auditoría
# Cancelas si no es lo que esperabas
```

---

## ✅ Ayuda Integrada

```bash
$ python auditoria.py -h

╔════════════════════════════════════════════════════════════════╗
║          AUDITORÍA DE SWITCHES - AYUDA                        ║
╚════════════════════════════════════════════════════════════════╝

USO:
  python auditoria.py              Ejecutar auditoría normal
  python auditoria.py -setup       Generar credenciales.yaml desde switches.txt
  python auditoria.py -users       Alias para -setup
  python auditoria.py -h           Mostrar esta ayuda

DESCRIPCIÓN:
  auditoria.py          Ejecuta auditoría de switches
  auditoria.py -setup   Modo SETUP: Genera credenciales.yaml desde switches.txt

FLUJO RECOMENDADO:
  1. python auditoria.py -setup
  2. Editar credenciales.yaml
  3. python auditoria.py
  4. Revisar auditoria_switches_*.xlsx y logs/

...
```

---

## 🚨 Troubleshooting

### "Archivo 'switches.txt' no encontrado"
Verificar que `switches.txt` existe en el directorio del proyecto.

### "Se encontraron 0 IPs"
Verificar que `switches.txt` tiene IPs válidas, una por línea.

### "Credenciales incorrectas después del setup"
Después de ejecutar `-setup`:
1. Editar `credenciales.yaml`
2. Cambiar `username` y `password`
3. Guardar archivo
4. Ejecutar: `python auditoria.py`

### Quiero regenerar el archivo
```bash
# Opción 1: Ejecutar -setup y responder "s" cuando pregunte
$ python auditoria.py -setup

# Opción 2: Eliminar el archivo y ejecutar -setup
$ rm credenciales.yaml
$ python auditoria.py -setup
```

---

## 📌 Resumen

| Aspecto | Descripción |
|---------|-------------|
| **Comando** | `python auditoria.py -setup` o `-users` |
| **Entrada** | `switches.txt` (lista de IPs) |
| **Salida** | `credenciales.yaml` (estructura YAML) |
| **Acción posterior** | Editar usuario/contraseña |
| **¿Ejecuta auditoría?** | NO (solo genera configuración) |
| **Tiempo de ejecución** | ~1 segundo |

---

**Version:** 1.0  
**Fecha:** 2026-12-17  
**Status:** ✅ Funcional y verificado
