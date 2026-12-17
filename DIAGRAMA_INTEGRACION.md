---
# DIAGRAMA: INTEGRACIÓN DE CREDENCIALES

## Flujo de Cargar Credenciales en auditoria.py

```
┌─────────────────────────────────────────────────────────────┐
│                   INICIO: auditoria.py                      │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
        ┌──────────────────────────────┐
        │  Importar dependencias:      │
        │  - netmiko                   │
        │  - openpyxl                  │
        │  - CredentialManager ✨ NUEVO│
        └────────────┬─────────────────┘
                     │
                     ▼
        ┌──────────────────────────────┐
        │ Validar estructura proyecto  │
        │ - logs/ existe               │
        │ - drivers/ existe            │
        │ - switches.txt existe        │
        └────────────┬─────────────────┘
                     │
                     ▼
        ┌──────────────────────────────────────────┐
        │ CARGA DE CREDENCIALES DESDE YAML ✨      │
        │                                          │
        │ creds = CredentialManager("credenciales.yaml")
        │ usuario, password, secret = \            │
        │   creds.get_ssh_credentials()            │
        │                                          │
        │ Si error:                                │
        │  → Instrucciones de setup                │
        │  → Salir                                 │
        └────────────┬─────────────────────────────┘
                     │
                     ▼
        ┌──────────────────────────────┐
        │ Leer IPs desde switches.txt  │
        │ (12 IPs validadas)           │
        └────────────┬─────────────────┘
                     │
                     ▼
        ┌──────────────────────────────────────────┐
        │  BUCLE: Procesar cada switch (12x)      │
        │                                          │
        │  Para cada IP:                           │
        │  1. Detectar dispositivo (SSH)           │
        │  2. Cargar driver (Cisco/Aruba/etc)      │
        │  3. Conectar con credenciales YAML ✨    │
        │  4. Ejecutar comandos                    │
        │  5. Recolectar datos (13 campos)         │
        │  6. Desconectar                          │
        │                                          │
        │  Manejar errores:                        │
        │  - Timeout → Reintentar                  │
        │  - Auth Error → Reportar                 │
        │  - Otros → Registrar                     │
        └────────────┬─────────────────────────────┘
                     │
                     ▼
        ┌──────────────────────────────┐
        │ Generar Excel (4 pestañas)   │
        │ - Inventario_Interfaces      │
        │ - Resumen_General            │
        │ - Equipos_Con_Errores        │
        │ - Auditoria_Metadata         │
        └────────────┬─────────────────┘
                     │
                     ▼
        ┌──────────────────────────────┐
        │ Imprimir resumen en log      │
        │ - Equipos exitosos           │
        │ - Equipos con error          │
        │ - Tiempo de ejecución        │
        └────────────┬─────────────────┘
                     │
                     ▼
        ┌──────────────────────────────┐
        │  Limpiar credenciales        │
        │  (usuario = None)            │
        │  (password = None)           │
        │  (secret = None)             │
        └────────────┬─────────────────┘
                     │
                     ▼
        ┌──────────────────────────────┐
        │       FIN (exitoso)          │
        └──────────────────────────────┘
```

---

## Estructura de Datos: Credenciales YAML

```yaml
credenciales.yaml
├── ssh (dict)
│   ├── username: str          # Usuario SSH
│   ├── password: str          # Contraseña SSH
│   ├── port: int              # Puerto (default 22)
│   └── timeout: int           # Timeout en segundos
│
├── enable (dict)
│   └── secret: str            # Enable secret (opcional)
│
├── switches (list)
│   ├── [0] (dict)
│   │   ├── ip: str            # "10.91.140.1"
│   │   ├── hostname: str      # "WSB-P1-SWITCHER-01"
│   │   ├── type: str          # "cisco_ios"
│   │   ├── enabled: bool      # true/false
│   │   ├── username: str      # (opcional) Usuario específico
│   │   └── password: str      # (opcional) Contraseña específica
│   │
│   └── [n] ...                # Más switches
│
├── logging (dict)
│   ├── level: str             # "INFO", "DEBUG"
│   ├── directory: str         # "logs"
│   └── format: str            # Formato de log
│
└── excel (dict)
    ├── output_directory: str  # "resultados"
    ├── columns: int           # 13
    └── timestamp_format: str  # "%Y%m%d_%H%M%S"
```

---

## Clases y Métodos: CredentialManager

```
CredentialManager
│
├── __init__(config_file="credenciales.yaml")
│   └── Carga y valida el archivo YAML
│
├── get_ssh_credentials(switch=None)
│   └── Retorna: (usuario, password, enable_secret)
│
├── get_switches()
│   └── Retorna: List[Dict] con todos los switches
│
├── get_switch_ips()
│   └── Retorna: List[str] solo IPs de switches
│
├── get_logging_config()
│   └── Retorna: Dict con configuración de logging
│
├── get_excel_config()
│   └── Retorna: Dict con configuración de Excel
│
└── get_full_config()
    └── Retorna: Dict completo de configuración
```

---

## Integración en auditoria.py

```python
# LÍNEA 1-20: Importaciones
import os, sys, importlib, logging, re, inspect, time
from datetime import datetime
from getpass import getpass
from netmiko import ConnectHandler, SSHDetect
from netmiko.exceptions import NetmikoTimeoutException
import openpyxl
from credential_manager import CredentialManager  # ✨ NUEVO

# LÍNEA 400+: Función main()
def main():
    # Validaciones iniciales
    validar_dependencias()
    validar_estructura_proyecto()
    
    # Leer IPs desde switches.txt
    ips_validas = []
    with open(SWITCHES_FILE, "r", encoding="utf-8") as f:
        for linea in f:
            ip = validar_linea_switches(linea)
            if ip:
                ips_validas.append(ip)
    
    # ✨ CARGA DE CREDENCIALES DESDE YAML
    try:
        creds_manager = CredentialManager("credenciales.yaml")
        usuario, password, secret = creds_manager.get_ssh_credentials()
        logger.info("✓ Credenciales cargadas desde credenciales.yaml")
    except FileNotFoundError as e:
        logger.critical(f"❌ {e}")
        logger.info("   1. cp credenciales.example.yaml credenciales.yaml")
        logger.info("   2. Editar credenciales.yaml con tus valores")
        logger.info("   3. python auditoria.py")
        sys.exit(1)
    
    # Procesar equipos con credenciales cargadas
    for idx, ip in enumerate(ips_validas, 1):
        try:
            hostname, marca, filas = procesar_equipo(
                ip, usuario, password, secret
            )
            # ... guardar resultados ...
        except Exception as e:
            # ... manejar errores ...
            pass
```

---

## Comparativa: ANTES vs AHORA

```
╔════════════════════════════════════╦════════════════════════════════════╗
║          ANTES (Interactivo)       ║        AHORA (YAML)                ║
╠════════════════════════════════════╬════════════════════════════════════╣
║ $ python auditoria.py              ║ $ python auditoria.py              ║
║                                    ║                                    ║
║ 👤 Usuario SSH: admin              ║ 2026-12-17 15:47 [INFO]            ║
║ 🔑 Contraseña SSH: ****            ║ ✓ Credenciales cargadas desde      ║
║ 🔐 Enable secret: (Enter)           ║   credenciales.yaml                ║
║                                    ║ 2026-12-17 15:47 [INFO]            ║
║ [1/12] Procesando 10.91.140.1...   ║ [1/12] Procesando 10.91.140.1...   ║
║ ...                                ║ ...                                ║
╠════════════════════════════════════╬════════════════════════════════════╣
║ ❌ Requiere input manual           ║ ✅ Totalmente automatizado         ║
║ ❌ No se puede dejar sin atención  ║ ✅ Se puede dejar corriendo        ║
║ ❌ Credenciales en terminal        ║ ✅ Credenciales en archivo         ║
║ ❌ No se puede programar (cron)    ║ ✅ Se puede programar (cron)       ║
║ ❌ Difícil de auditar              ║ ✅ Fácil de revisar                ║
╚════════════════════════════════════╩════════════════════════════════════╝
```

---

## Archivos del Proyecto

```
proyecto/
│
├── auditoria.py ✨ MODIFICADO
│   └── Importa CredentialManager
│       Carga credenciales desde YAML
│       Ya no pide input interactivo
│
├── credential_manager.py (sin cambios)
│   └── Lee YAML y retorna credenciales
│
├── credenciales.example.yaml ✅ PLANTILLA
│   └── Se commitea a git (como referencia)
│
├── credenciales.yaml ✨ CREADO POR USUARIO
│   └── NO se commitea (.gitignore)
│       Contiene credenciales reales
│
├── verificar_integracion.py ✨ NUEVO
│   └── Verifica que todo está integrado
│
└── INTEGRACION_CREDENCIALES.md ✨ NUEVO
    └── Documentación completa
```

---

## Checklist: Verificación

```
✅ Archivo auditoria.py modificado
✅ Importa CredentialManager
✅ Carga credenciales desde YAML
✅ No tiene input() de credenciales
✅ Archivo credential_manager.py funcional
✅ credenciales.example.yaml disponible
✅ credenciales.yaml creado
✅ .gitignore protege credenciales.yaml
✅ Script verificar_integracion.py funcional
✅ Documentación completa
✅ Tested: Script se ejecuta correctamente
```

---

**Versión:** 1.0 | **Status:** ✅ Completado | **Fecha:** 2026-12-17
