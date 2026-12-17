# 📊 Arquitectura del Proyecto: Auditoría Automatizada de Interfaces de Red

## Diagrama General de la Estructura

```
┌─────────────────────────────────────────────────────────────────────┐
│          AUDITORÍA AUTOMATIZADA DE INTERFACES DE RED                │
└─────────────────────────────────────────────────────────────────────┘

                            ┌──────────────┐
                            │  auditoria   │
                            │    .py       │
                            │  (Core)      │
                            └──────┬───────┘
                                   │
              ┌────────────────────┼────────────────────┐
              │                    │                    │
              ▼                    ▼                    ▼
        ┌──────────┐         ┌──────────┐         ┌──────────┐
        │ ENTRADA  │         │DETECCIÓN │         │ DRIVERS  │
        └──────────┘         │DINÁMMICA │         │ CARGABLES│
              │              └──────────┘         └──────────┘
              │                    │                    │
         ┌────▼────┐          ┌────▼────┐          ┌────▼────┐
         │switches │          │ SSH     │          │driver_  │
         │  .txt   │          │Autodetc │          │cisco.py │
         │(IPs)    │          │(Marca)  │          │          │
         └─────────┘          └─────────┘          ├──────────┤
                                                   │driver_   │
                                                   │aruba.py  │
                                                   └──────────┘
              │                    │                    │
              └────────────────────┼────────────────────┘
                                   │
                    ┌──────────────▼──────────────┐
                    │  EXTRACCIÓN Y PARSING       │
                    │  (13 Campos Unificados)     │
                    └──────────────┬──────────────┘
                                   │
              ┌────────────────────┼────────────────────┐
              │                    │                    │
              ▼                    ▼                    ▼
        ┌──────────┐         ┌──────────┐         ┌──────────┐
        │ LOGS/    │         │  EXCEL   │         │TOLERANCIA│
        │Bitácora  │         │ Report   │         │ A FALLOS │
        │          │         │          │         │          │
        │logs/     │         │auditoria │         │ (Aislado │
        │audit_... │         │_switches │         │  por IP) │
        │  .log    │         │_...xlsx  │         │          │
        └──────────┘         └──────────┘         └──────────┘
              │                    │                    │
              ├────────┬───────────┤                    │
              │        │           │                    │
         ┌────▼────┐  │   ┌────────▼────────┐    ┌────▼──────┐
         │Errores  │  │   │  3 Pestañas:    │    │ Categorías│
         │Detallado│  │   ├─────────────────┤    │ de Error: │
         │s        │  │   │1.Inventario_Int │    │• No Alcz. │
         │         │  │   │2.Resumen_Gral   │    │• Auth Fail│
         │         │  │   │3.Equip_Errores  │    │• Sin Drv  │
         │         │  │   └─────────────────┘    │• CLI Fail │
         └────────┬┘  │                           └───────────┘
                  │   │
                  └───┴─► REPORTE EJECUTIVO (Consola/Log)
```

---

## 🔄 Flujo de Ejecución Detallado

```
INICIO
  │
  ├─► Leer switches.txt (IPs)
  │
  ├─► Solicitar Credenciales SSH
  │
  └─► PARA CADA IP:
      │
      ├─► Conexión SSH + Autodetección
      │   (fingerprinting → Cisco/Aruba/Otro)
      │
      ├─► Cargar driver dinámicamente
      │   importlib.import_module(driver_<marca>)
      │
      ├─► Ejecutar comandos específicos del driver
      │   • Cisco: show interfaces status + show running-config
      │   • Aruba: show interface brief + show running-config
      │
      ├─► Parsear y normalizar 13 campos
      │
      ├─► Consolidar en tabla unificada
      │
      └─► MANEJO DE ERRORES (Aislado por IP):
          ├─ No alcanzado → Log + Resumen
          ├─ Auth fallida → Log + Resumen
          ├─ Sin driver  → Log + Resumen
          └─ Fallo CLI  → Log + Resumen
              (Continúa con siguiente IP)
  │
  └─► GENERAR SALIDAS:
      ├─ auditoria_switches_YYYYMMDD_HHMM.xlsx
      └─ logs/auditoria_YYYYMMDD_HHMM.log
```

---

## 📁 Estructura de Archivos del Proyecto

```
script - auditoria_interface_red/
│
├── 📄 PLAN.md ...................... Documentación técnica detallada
├── 📄 ARQUITECTURA.md .............. Este archivo (diagrama del proyecto)
├── 📄 requirements.txt ............. Dependencias (netmiko, openpyxl)
├── 📄 auditoria.py ................. Script principal (núcleo)
├── 📄 switches.txt ................. Inventario de IPs a auditar
│
├── 📂 drivers/ ..................... Módulos por fabricante
│   ├── __init__.py ................. Inicializador de paquete
│   ├── driver_cisco.py ............. Cisco IOS/IOS-XE
│   └── driver_aruba.py ............. ArubaOS-CX
│
└── 📂 logs/ (AUTO) ................. Bitácoras generadas automáticamente
    └── auditoria_YYYYMMDD_HHMM.log
```

---

## 🎯 Modelo de Datos (13 Campos Unificados)

| # | Campo | Tipo | Fuente | Descripción |
|---|-------|------|--------|-------------|
| 1 | Fabricante | String | Driver | Marca del equipo (Cisco, Aruba) |
| 2 | Hostname | String | Prompt SSH | Nombre configurado en el switch |
| 3 | IP_Switch | String | switches.txt | Dirección IP de gestión |
| 4 | Interfaz | String | show status/brief | Identificador del puerto |
| 5 | Estado_Operativo | String | Status/Brief | connected, notconnect, disabled |
| 6 | Duplex_Velocidad | String | Status/Brief | Negociación y velocidad |
| 7 | Tipo_Medio | String | Status/Brief | Tipo físico o transceiver |
| 8 | Descripcion | String | Running-Config | Etiqueta configurada |
| 9 | Modo_Puerto | String | Running-Config | Access, Trunk, Dynamic |
| 10 | VLAN_Acceso_Nativa | String | Config | ID de VLAN asignada |
| 11 | VLANs_Permitidas_Trunk | String | Config | Rango de VLANs permitidas |
| 12 | Seguridad_STP | String | Config | PortFast, BPDU-Guard, etc |
| 13 | Configuracion_Completa | Text | Running-Config | Bloque completo de comandos |

---

## 🏗️ Componentes Principales

### 1. **Core: auditoria.py**
- Punto de entrada central
- Gestión de credenciales SSH
- Autodetección de fabricantes (fingerprinting)
- Carga dinámica de drivers mediante `importlib`
- Consolidación de datos
- Generación de Excel y logs
- Manejo centralizado de errores

### 2. **Drivers Dinámicos (drivers/)**
- `driver_cisco.py`: Cisco IOS / IOS-XE
  - Comandos: `show interfaces status`, `show running-config`
  - Parsing específico para equipos Cisco
  
- `driver_aruba.py`: ArubaOS-CX
  - Comandos: `show interface brief`, `show running-config interface`
  - Parsing específico para equipos Aruba

Cada driver implementa la función estándar:
```python
def recolectar(conn, ip, hostname) -> list[list]:
    # Retorna lista de listas con 13 columnas estandarizadas
```

### 3. **Entrada de Datos**
- `switches.txt`: Inventario de direcciones IP
  - Una IP por línea
  - Soporta comentarios con `#`
  - Ignora líneas vacías

### 4. **Salidas Generadas**

#### Excel Report: `auditoria_switches_YYYYMMDD_HHMM.xlsx`
- **Pestaña 1 - Inventario_Interfaces:** 
  - Consolidado completo de todos los puertos
  - Autofiltros activados
  - Ajuste automático de columnas

- **Pestaña 2 - Resumen_General:**
  - Listado de todas las IPs evaluadas
  - Estados: EXITOSO, ERROR, OMITIDO

- **Pestaña 3 - Equipos_Con_Errores:**
  - Vista filtrada de equipos fallidos
  - Clasificación por categoría de error
  - Timestamps de ejecución

#### Logs: `logs/auditoria_YYYYMMDD_HHMM.log`
- Bitácora detallada de errores
- Categorías de fallo:
  - No Alcanzado / Timeout
  - Credenciales Incorrectas
  - Sin Driver / Marca No Soportada
  - Fallo en Comandos CLI

---

## 🛡️ Tolerancia a Fallos

El sistema está diseñado para **continuar ejecución** incluso con fallos individuales:

```
Para cada IP:
  ├─ Si no alcanza → Registra, continúa
  ├─ Si falla auth → Registra, continúa
  ├─ Si falla CLI → Registra, continúa
  └─ Si es éxito → Agrega datos, continúa
```

Ningún error en un equipo interrumpe la auditoría masiva.

---

## 🚀 Escalabilidad (Agregar Nuevos Fabricantes)

Para incorporar una nueva marca (ej. Mikrotik, Fortinet, Huawei):

1. **Crear archivo:** `drivers/driver_<marca>.py`
2. **Implementar función estándar:**
   ```python
   def recolectar(conn, ip, hostname) -> list[list]:
       # Ejecutar comandos específicos
       # Parsear salidas
       # Retornar lista de 13 columnas por puerto
   ```
3. **Registrar identificador SSH:** En el core, agregar fingerprint de la marca
4. **Sin modificaciones al core:** No requiere cambios en `auditoria.py`

---

## 📊 Resumen Ejecutivo

| Aspecto | Descripción |
|--------|-------------|
| **Objetivo** | Auditar interfaces de switches multi-fabricante vía SSH |
| **Fabricantes Soportados** | Cisco IOS/IOS-XE, ArubaOS-CX (escalable) |
| **Formato de Salida** | Excel + Logs detallados |
| **Tolerancia a Fallos** | Aislada por equipo (continúa en fallos) |
| **Normalización** | 13 campos unificados por puerto |
| **Extensibilidad** | Drivers dinámicos sin modificar core |
| **Automatización** | SSH sin credenciales hardcodeadas |

---

**Última actualización:** Diciembre 2026
**Proyecto:** Auditoría Automatizada de Interfaces de Red
