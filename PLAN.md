# Plan del Proyecto: Auditoría Automatizada de Interfaces de Red

## 1. Objetivo
Automatizar la recolección, normalización y consolidación de configuraciones y estados operativos de puertos de switches multi-fabricante (Cisco IOS/IOS-XE y ArubaOS-CX) vía SSH, generando un reporte unificado en Excel y una bitácora detallada de errores sin detener la ejecución ante fallos individuales.

---

## 2. Arquitectura y Estructura de Archivos

El proyecto utiliza un diseño modular basado en **carga dinámica de drivers** (`drivers/`). Esto permite incorporar nuevos fabricantes en el futuro sin modificar el núcleo principal (`auditoria.py`).

```text
script - auditoria_interface_red/
├── PLAN.md                      # Documentación técnica del proyecto
├── requirements.txt             # Dependencias externas (netmiko, openpyxl)
├── switches.txt                 # Inventario de direcciones IP a auditar
├── auditoria.py                 # Núcleo central: autodetección, manejo de errores, logs y Excel
├── logs/                        # Carpeta generada automáticamente con logs por ejecución
│   └── auditoria_YYYYMMDD_HHMM.log
└── drivers/                     # Módulos específicos por fabricante
    ├── __init__.py              # Inicializador de paquete Python
    ├── driver_cisco.py          # Comandos y parsing para Cisco IOS / IOS-XE
    └── driver_aruba.py          # Comandos y parsing para ArubaOS-CX
```

---

## 3. Flujo de Ejecución

1. **Lectura de Inventario:** Carga las IPs desde `switches.txt` (ignorando líneas vacías o comentadas con `#`) y solicita credenciales SSH de forma segura en consola (`getpass`).
2. **Autodetección de Fabricante (`SSHDetect`):** Abre conexión SSH y realiza *fingerprinting* para identificar el sistema operativo (`cisco_ios`, `aruba_aoscx`, etc.).
3. **Delegación Dinámica (`importlib`):** Carga automáticamente `drivers/driver_<marca>.py` según el fabricante detectado.
4. **Extracción y Parsing por Driver:**
   * **Cisco (`driver_cisco.py`):** Ejecuta `show interfaces status` y `show running-config | section interface` (con *fallback* automático a `show running-config` si el equipo no soporta `| section`).
   * **Aruba (`driver_aruba.py`):** Ejecuta `no page`, `show interface brief` y `show running-config interface`.
5. **Estandarización:** Cada driver retorna una colección estructurada de 13 campos homogéneos por puerto, incluyendo la configuración cruda multilínea del bloque de interfaz.
6. **Consolidación y Reporte:** Imprime el resumen ejecutivo en consola/log y genera el archivo Excel con tres pestañas formateadas.

---

## 4. Modelo de Datos (Tabla Unificada)

| # | Campo | Origen | Descripción |
| :--- | :--- | :--- | :--- |
| 1 | `Fabricante` | Driver | Marca del equipo (`Cisco`, `Aruba`). |
| 2 | `Hostname` | Prompt CLI | Nombre configurado en el switch. |
| 3 | `IP_Switch` | `switches.txt` | Dirección IP de gestión del equipo. |
| 4 | `Interfaz` | Status / Brief | Identificador normalizado del puerto (`Gi1/0/1`, `1/1/1`, `Te1/1/2`). |
| 5 | `Estado_Operativo` | Status / Brief | Estado estandarizado (`connected`, `notconnect`, `disabled`). |
| 6 | `Duplex_Velocidad` | Status / Brief | Negociación y velocidad (`a-full / a-1000`, `1000 Mb/s`, `auto`). |
| 7 | `Tipo_Medio` | Status / Brief | Tipo físico o transceiver (`10/100/1000BaseTX`, `1GbT`, `SFP-10GBase-SR`). |
| 8 | `Descripcion` | Running-Config | Etiqueta completa configurada en la interfaz. |
| 9 | `Modo_Puerto` | Running-Config | `Access`, `Trunk` o `Dinamico (Auto)`. |
| 10 | `VLAN_Acceso_Nativa` | Ambos | ID de VLAN asignada (en Trunk indica `Nativa: <ID>`). |
| 11 | `VLANs_Permitidas_Trunk` | Running-Config | Rango de VLANs permitidas en troncales (`Todas` o lista específica). |
| 12 | `Seguridad_STP` | Running-Config | Funcionalidades activas (`PortFast`, `BPDU-Guard`, `Nonegotiate`, `Device-Tracking`). |
| 13 | `Configuracion_Completa` | Running-Config | Bloque completo de comandos de la interfaz (multilínea). |

---

## 5. Estructura de Salidas

### A. Archivo Excel (`auditoria_switches_YYYYMMDD_HHMM.xlsx`)
* **Pestaña 1 (`Inventario_Interfaces`):** Consolidado completo de todos los puertos de todos los equipos exitosos, con autofiltros y ajuste de texto.
* **Pestaña 2 (`Resumen_General`):** Listado de todas las IPs evaluadas indicando `EXITOSO`, `ERROR` u `OMITIDO`.
* **Pestaña 3 (`Equipos_Con_Errores`):** Vista filtrada y resaltada únicamente con los equipos que fallaron, clasificados por categoría de error y marca de tiempo.

### B. Tolerancia a Fallos y Logs (`logs/auditoria_YYYYMMDD_HHMM.log`)
El sistema aísla cada equipo en un bloque independiente de captura de excepciones para garantizar que un fallo no interrumpa la auditoría masiva:
* **No Alcanzado / Timeout:** Equipos apagados, sin ruta o con puerto 22 cerrado.
* **Credenciales Incorrectas:** Fallos de autenticación SSH (`NetmikoAuthenticationException`).
* **Sin Driver / Otra Marca:** Equipos detectados cuya marca aún no tiene módulo en `drivers/`.
* **Fallo en Comandos CLI:** Sintaxis no soportada o salidas vacías en el equipo.

---

## 6. Guía de Escalabilidad (Agregar Nuevos Fabricantes)
Para incorporar una nueva marca (ej. `mikrotik`, `fortinet`, `huawei`):
1. Crear `drivers/driver_<marca>.py`.
2. Implementar la función estándar `recolectar(conn, ip, hostname) -> list[list]` respetando el orden de las 13 columnas del modelo de datos.
3. No requiere modificaciones en `auditoria.py`.
