---
# FLUJO DE SETUP: Diagram y Especificación

## 🎯 Diagrama Principal: -setup vs Ejecución Normal

```
START
  │
  ├─→ ¿Qué argumento?
  │   │
  │   ├─→ "-setup", "-users", "-init"
  │   │   └─→ MODO SETUP
  │   │       └─→ Ir a [SETUP_FLOW]
  │   │
  │   ├─→ "-h", "--help", "-?"
  │   │   └─→ Mostrar AYUDA
  │   │       └─→ EXIT
  │   │
  │   └─→ (ninguno)
  │       └─→ MODO NORMAL (AUDITORÍA)
  │           └─→ Ir a [AUDIT_FLOW]
  │
  └─→ END
```

---

## 🔧 SETUP_FLOW: Generar credenciales.yaml desde switches.txt

```
SETUP START
  │
  ├─→ Validar switches.txt existe
  │   └─→ ❌ No existe → ERROR, EXIT
  │
  ├─→ Leer IPs desde switches.txt
  │   └─→ ✓ 12 IPs válidas
  │
  ├─→ ¿Existe credenciales.yaml?
  │   │
  │   ├─→ NO
  │   │   └─→ Crear nuevo
  │   │       └─→ Ir a [GENERAR]
  │   │
  │   ├─→ SÍ, pero VACÍO (<100 bytes)
  │   │   └─→ Sobrescribir automático
  │   │       └─→ Ir a [GENERAR]
  │   │
  │   └─→ SÍ, y CON CONTENIDO (>100 bytes)
  │       └─→ Pedir confirmación
  │           ├─→ Respuesta: s
  │           │   └─→ Sobrescribir
  │           │       └─→ Ir a [GENERAR]
  │           │
  │           └─→ Respuesta: n
  │               └─→ CANCELAR
  │                   └─→ EXIT (sin cambios)
  │
  ├─→ [GENERAR]
  │   ├─→ Generar cabecera YAML con instrucciones
  │   ├─→ Agregar credenciales SSH por defecto
  │   ├─→ Agregar enable secret
  │   ├─→ Agregar lista de switches con:
  │   │   ├─→ IP (desde switches.txt)
  │   │   ├─→ Hostname (auto: SWITCH-01, SWITCH-02, ...)
  │   │   ├─→ Type (alternado: cisco_ios, aruba_arubaos, ...)
  │   │   ├─→ Enabled: true
  │   │   └─→ Comentarios para usuario/password por equipo
  │   ├─→ Agregar configuración logging
  │   └─→ Agregar configuración Excel
  │
  ├─→ Guardar credenciales.yaml
  │   └─→ ✓ Archivo guardado
  │
  ├─→ Mostrar instrucciones
  │   ├─→ 1. Editar credenciales.yaml
  │   ├─→ 2. Cambiar usuario/password
  │   ├─→ 3. Ejecutar: python auditoria.py
  │   └─→ 4. Revisar reportes
  │
  └─→ SETUP END (sin ejecutar auditoría)
     └─→ EXIT (código 0)
```

---

## 🔄 AUDIT_FLOW: Ejecución Normal de Auditoría

```
AUDIT START
  │
  ├─→ Validar dependencias
  │   └─→ netmiko, openpyxl, paramiko
  │
  ├─→ Validar estructura proyecto
  │   ├─→ logs/ existe
  │   ├─→ drivers/ existe
  │   └─→ switches.txt existe
  │
  ├─→ Leer switches.txt
  │   └─→ 12 IPs válidas
  │
  ├─→ Cargar credenciales.yaml
  │   ├─→ ✓ Archivo existe
  │   ├─→ ✓ YAML válido
  │   ├─→ ✓ Estructura correcta
  │   └─→ usuario, password, enable_secret
  │
  ├─→ Procesar cada equipo
  │   └─→ Para cada IP (1 de 12):
  │       ├─→ Detectar device_type (Cisco/Aruba/etc)
  │       ├─→ Cargar driver correspondiente
  │       ├─→ Conectar con credenciales
  │       ├─→ Ejecutar comandos
  │       ├─→ Recolectar 13 campos por interfaz
  │       └─→ Registrar en resultados
  │
  ├─→ Generar Excel
  │   ├─→ Pestaña 1: Inventario_Interfaces
  │   ├─→ Pestaña 2: Resumen_General
  │   ├─→ Pestaña 3: Equipos_Con_Errores
  │   └─→ Pestaña 4: Auditoria_Metadata
  │
  ├─→ Generar Log
  │   └─→ logs/auditoria_YYYYMMDD_HHMMSS.log
  │
  ├─→ Mostrar resumen
  │   ├─→ Exitosos: X
  │   ├─→ Timeout: X
  │   ├─→ Credenciales incorrectas: X
  │   └─→ Otros errores: X
  │
  └─→ AUDIT END
     └─→ EXIT (código 0 si éxito, 1 si error)
```

---

## 📊 Tabla de Comparación: SETUP vs Auditoría

| Aspecto | SETUP (-setup) | Auditoría (normal) |
|---------|----------------|-------------------|
| **Entrada** | switches.txt | credenciales.yaml |
| **Procesa** | Lee IPs | Lee IPs |
| **Genera** | credenciales.yaml | Excel + Log |
| **Duración** | ~1 segundo | 2-5 minutos |
| **Conexiones SSH** | 0 | 12 |
| **Requiere credenciales válidas** | NO | SÍ |
| **Cierra después** | Inmediato | Tras procesar |
| **Propósito** | Preparar config | Auditar equipos |

---

## 🔄 Flujo Completo de Usuario (Primera Vez)

```
1. INSTALACIÓN
   └─→ $ python auditoria.py -h
       └─→ Ver ayuda

2. CONFIGURAR
   └─→ $ python auditoria.py -setup
       ├─→ Lee switches.txt (12 IPs)
       ├─→ Crea credenciales.yaml
       └─→ Muestra instrucciones

3. EDITAR
   └─→ Abrir credenciales.yaml
       ├─→ Cambiar username
       ├─→ Cambiar password
       └─→ Guardar

4. EJECUTAR
   └─→ $ python auditoria.py
       ├─→ Carga credenciales.yaml
       ├─→ Conecta a 12 switches
       ├─→ Recolecta interfaces
       └─→ Genera reportes

5. REVISAR
   └─→ $ ls -la auditoria_switches_*.xlsx
       └─→ Abrir en Excel
   └─→ $ tail logs/auditoria_*.log
       └─→ Ver log detallado
```

---

## 🎯 Árboles de Decisión

### Decisión 1: ¿Qué modo ejecutar?

```
Usuario ejecuta: python auditoria.py [ARG]
  │
  ├─→ ARG ∈ {"-setup", "-users", "-init"}
  │   └─→ SETUP MODE
  │       └─→ Generar credenciales.yaml desde switches.txt
  │
  ├─→ ARG ∈ {"-h", "--help", "-?"}
  │   └─→ HELP MODE
  │       └─→ Mostrar mensaje de ayuda
  │
  └─→ ARG = ∅ (vacío)
      └─→ AUDIT MODE
          └─→ Ejecutar auditoría normal
```

### Decisión 2: ¿Sobrescribir credenciales.yaml?

```
Archivo credenciales.yaml
  │
  ├─→ NO EXISTE
  │   └─→ Crear nuevo ✓
  │
  ├─→ EXISTE (< 100 bytes)
  │   └─→ Sobrescribir automático ✓
  │
  └─→ EXISTE (>= 100 bytes)
      └─→ Preguntar al usuario
          ├─→ Respuesta: s → Sobrescribir ✓
          └─→ Respuesta: n → Cancelar ✗
```

---

## 📝 Especificación de Entrada/Salida

### SETUP: Entrada
- **Archivo:** `switches.txt`
- **Formato:** Una IP por línea
- **Validación:** IPv4 válido
- **Ejemplo:**
  ```
  10.91.140.1
  10.91.140.2
  ...
  ```

### SETUP: Salida
- **Archivo:** `credenciales.yaml`
- **Formato:** YAML válido
- **Secciones:**
  1. Cabecera con instrucciones
  2. SSH credentials
  3. Enable secret
  4. Lista de switches (desde switches.txt)
  5. Logging config
  6. Excel config

---

## ⚙️ Especificación de Funciones

### Función: `manejar_argumentos()`
```python
def manejar_argumentos():
    """Detecta y procesa argumentos de línea de comandos"""
    
    if len(sys.argv) > 1:
        arg = sys.argv[1].lower()
        
        if arg in ['-setup', '-users', '-init']:
            # Ejecutar setup
            setup_credenciales(BASE_DIR)
            sys.exit(0)
        
        elif arg in ['-h', '--help', '-?']:
            # Mostrar ayuda
            mostrar_ayuda()
            sys.exit(0)
```

### Función: `setup_credenciales(base_dir)`
```python
def setup_credenciales(base_dir="."):
    """
    Genera credenciales.yaml desde switches.txt
    
    Returns:
        bool: True si éxito, False si cancelado
    """
    # 1. Verificar switches.txt existe
    # 2. Leer IPs
    # 3. Verificar/preguntar sobre credenciales.yaml
    # 4. Generar estructura YAML
    # 5. Guardar archivo
    # 6. Mostrar instrucciones
```

---

## 🔒 Seguridad

### Setup (-setup)
- ✅ No conecta a equipos reales
- ✅ No requiere credenciales válidas
- ✅ Solo lee switches.txt
- ✅ Solo escribe credenciales.yaml

### Auditoría (normal)
- ✅ Lee credenciales.yaml
- ✅ Conecta con SSH
- ✅ Requiere credenciales válidas
- ✅ Genera reportes

---

## 📊 Estadísticas Esperadas

### Archivo switches.txt
- Líneas: 12
- IPs válidas: 12
- Formato: 1 IP por línea

### Archivo credenciales.yaml generado
- Tamaño: ~2-3 KB
- Líneas: 150-200
- Switches: 12
- Comentarios: Abundantes

### Tiempo de ejecución
- Setup: ~1 segundo
- Auditoría: 2-5 minutos (depende de latencia)

---

**Version:** 1.0  
**Fecha:** 2026-12-17  
**Status:** ✅ Completado y verificado
