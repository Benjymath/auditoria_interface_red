"""
Auditoría Automatizada de Interfaces de Red
Extrae, normaliza y consolida configuraciones de switches multi-fabricante vía SSH
"""

import os
import sys
import importlib
import logging
import re
import inspect
import time
import threading
from datetime import datetime
from getpass import getpass
from concurrent.futures import ThreadPoolExecutor, as_completed
from netmiko import ConnectHandler, SSHDetect
from netmiko.exceptions import NetmikoTimeoutException, NetmikoAuthenticationException
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
from credential_manager import CredentialManager
from setup_credentials import setup_credenciales

# ============ MANEJADOR DE ARGUMENTOS Y SETUP ============
def manejar_argumentos():
    """
    Detecta y procesa argumentos de línea de comandos.
    
    Argumentos soportados:
      -setup        Genera credenciales.yaml desde switches.txt
      -users        Alias para -setup
      --workers N   Número de threads paralelos (default: 4, min: 1)
      -h, --help    Muestra ayuda
    
    Returns:
        num_workers: Número de workers para ThreadPoolExecutor (default: 4)
    """
    num_workers = 4  # Default
    
    if len(sys.argv) > 1:
        for idx, arg in enumerate(sys.argv[1:], 1):
            arg_lower = arg.lower()
            
            if arg_lower in ['-setup', '-users', '-init']:
                # Ejecutar setup y salir
                BASE_DIR = os.path.dirname(os.path.abspath(__file__))
                exito = setup_credenciales(BASE_DIR)
                sys.exit(0 if exito else 1)
            
            elif arg_lower in ['-h', '--help', '-?']:
                mostrar_ayuda()
                sys.exit(0)
            
            elif arg_lower == '--workers':
                # Próximo argumento es el número de workers
                if idx < len(sys.argv) - 1:
                    try:
                        num_workers = int(sys.argv[idx + 1])
                        if num_workers < 1:
                            print("❌ Error: --workers debe ser >= 1")
                            sys.exit(1)
                        if num_workers > 16:
                            print("⚠️  Advertencia: --workers > 16 puede sobrecargar la red")
                            num_workers = 16
                    except ValueError:
                        print(f"❌ Error: --workers requiere un número entero")
                        sys.exit(1)
    
    return num_workers


def mostrar_ayuda():
    """Muestra mensaje de ayuda con todas las opciones disponibles."""
    print("""
╔════════════════════════════════════════════════════════════════╗
║          AUDITORÍA DE SWITCHES - AYUDA                        ║
╚════════════════════════════════════════════════════════════════╝

USO:
  python auditoria.py              Ejecutar auditoría (4 workers)
  python auditoria.py --workers 6  Ejecutar con 6 threads paralelos
  python auditoria.py --workers 1  Modo secuencial (debug)
  python auditoria.py -setup       Generar credenciales.yaml desde switches.txt
  python auditoria.py -users       Alias para -setup
  python auditoria.py -h           Mostrar esta ayuda

PARALELISMO:

  Número de workers (threads):
  - 1  → Secuencial (lento, útil para debug)
  - 2  → Ligero
  - 4  → Recomendado (default) ⭐
  - 6  → Rápido
  - 8+ → Muy rápido (riesgo: sobrecargar switches)

  Tiempo aproximado (12 switches, 15-45 seg c/u):
  - 1 worker  : ~180 seg (3 minutos)
  - 4 workers : ~90 seg  (1.5 minutos) ⚡
  - 6 workers : ~60 seg  (1 minuto)   ⚡⚡

DESCRIPCIÓN:

  auditoria.py
    └─ Ejecuta auditoría de interfaces de switches
       Procesa múltiples switches en PARALELO (default: 4 threads)
       Lee credenciales desde credenciales.yaml
       Genera reporte Excel y logs sincronizados

  auditoria.py -setup (o -users)
    └─ Modo SETUP: Genera credenciales.yaml desde switches.txt
       1. Lee todas las IPs en switches.txt
       2. Crea estructura YAML con comentarios
       3. Permite agregar credenciales diferentes por equipo
       4. Cierra sin ejecutar auditoría

FLUJO RECOMENDADO:

  1. Verificar switches.txt tiene las IPs correctas
  2. Ejecutar: python auditoria.py -setup
  3. Editar: credenciales.yaml con tus valores
  4. Ejecutar: python auditoria.py              (o --workers N)
  5. Revisar: auditoria_switches_*.xlsx y logs/

ARCHIVOS IMPORTANTES:

  switches.txt              Lista de IPs de switches (uno por línea)
  credenciales.yaml        Configuración de credenciales (creado por -setup)
  credenciales.example.yaml Plantilla de referencia
  auditoria_switches_*.xlsx Reporte generado
  logs/auditoria_*.log     Archivo de log detallado""")


# ============ CONFIGURACIÓN Y VALIDACIÓN INICIAL ============
DEPENDENCIAS_REQUERIDAS = {
    'netmiko': 'SSH connection and autodetection',
    'openpyxl': 'Excel file generation',
    'paramiko': 'SSH protocol support'
}

ESTRUCTURA_DRIVER_ESPERADA = {
    "recolectar": ["conn", "ip", "hostname"]
}
CAMPOS_ESPERADOS = 13
HEADERS_EXCEL = [
    "Fabricante", "Hostname", "IP_Switch", "Interfaz", "Estado_Operativo",
    "Duplex_Velocidad", "Tipo_Medio", "Descripcion",
    "Modo_Puerto", "VLAN_Acceso_Nativa", "VLANs_Permitidas_Trunk", "Seguridad_STP",
    "Configuracion_Completa"
]

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_DIR = os.path.join(BASE_DIR, "logs")
DRIVERS_DIR = os.path.join(BASE_DIR, "drivers")
SWITCHES_FILE = os.path.join(BASE_DIR, "switches.txt")

# Crear logs/ INMEDIATAMENTE antes de cualquier otra cosa
os.makedirs(LOG_DIR, exist_ok=True)


def validar_dependencias():
    """Verifica que todas las dependencias requeridas estén instaladas."""
    faltantes = []
    for paquete in DEPENDENCIAS_REQUERIDAS.keys():
        try:
            __import__(paquete)
        except ImportError:
            faltantes.append(paquete)
    
    if faltantes:
        print(f"❌ Error: Faltan las siguientes dependencias: {', '.join(faltantes)}")
        print(f"   Instala con: pip install -r requirements.txt")
        sys.exit(1)
    print("✓ Todas las dependencias validadas correctamente.")


def validar_estructura_proyecto():
    """Verifica que la estructura del proyecto sea correcta."""
    # logs/ ya fue creado arriba
    # os.makedirs(LOG_DIR, exist_ok=True)  # Ya no necesario
    
    if not os.path.isdir(DRIVERS_DIR):
        print(f"❌ Error: No existe la carpeta '{DRIVERS_DIR}'")
        sys.exit(1)
    
    if not os.path.isfile(SWITCHES_FILE):
        print(f"❌ Error: No existe '{SWITCHES_FILE}'")
        print(f"   Crea el archivo con una IP por línea.")
        sys.exit(1)
    
    print("✓ Estructura del proyecto validada correctamente.")


# ============ CONFIGURACIÓN DE LOGS ============
archivo_log = os.path.join(LOG_DIR, f"auditoria_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")

# Crear handlers con encoding UTF-8 explícito
file_handler = logging.FileHandler(archivo_log, encoding="utf-8")
# Para Windows, configurar el stream con UTF-8
stream_handler = logging.StreamHandler(sys.stdout)
if sys.stdout.encoding != 'utf-8':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        file_handler,
        stream_handler
    ]
)

logger = logging.getLogger(__name__)

# ============ SUPRIMIR LOGS VERBOSOS DE LIBRERÍAS EXTERNAS ============
# netmiko y paramiko generan muchos logs de DEBUG que saturan el archivo de log
# Mantener DEBUG solo para nuestro script
logging.getLogger('netmiko').setLevel(logging.WARNING)
logging.getLogger('paramiko').setLevel(logging.WARNING)
logging.getLogger('paramiko.transport').setLevel(logging.WARNING)
logging.getLogger('paramiko.sftp').setLevel(logging.WARNING)
logging.getLogger('paramiko.auth_handler').setLevel(logging.WARNING)


# ============ VALIDACIÓN Y CARGA DE DRIVERS ============
def validar_driver(driver_module, marca):
    """Valida que el driver tenga la estructura correcta."""
    if not hasattr(driver_module, 'recolectar'):
        raise ValueError(
            f"Driver '{marca}' no tiene función 'recolectar()'. "
            f"Debe implementar: def recolectar(conn, ip, hostname) -> list[list]"
        )
    
    func = getattr(driver_module, 'recolectar')
    sig = inspect.signature(func)
    parametros = list(sig.parameters.keys())
    
    esperados = ESTRUCTURA_DRIVER_ESPERADA['recolectar']
    if parametros != esperados:
        raise ValueError(
            f"Driver '{marca}': función recolectar() tiene parámetros {parametros}, "
            f"se esperaba {esperados}"
        )
    
    logger.debug(f"✓ Driver '{marca}' validado correctamente")
    return True


def cargar_driver(device_type):
    """Carga dinámicamente 'drivers/driver_<marca>.py' según la detección SSH."""
    marca = device_type.split("_")[0].lower()
    if marca == "hp":
        marca = "aruba"
    
    nombre_modulo = f"drivers.driver_{marca}"
    try:
        driver = importlib.import_module(nombre_modulo)
        validar_driver(driver, marca)
        return driver, marca
    except ModuleNotFoundError:
        logger.warning(f"Driver no encontrado: {nombre_modulo}")
        return None, marca
    except ValueError as e:
        logger.error(f"Error en validación de driver: {e}")
        raise


# ============ VALIDACIÓN DE IPs ============
def validar_ip(ip):
    """Verifica que sea una dirección IP válida en formato IPv4."""
    patron_ipv4 = r'^(\d{1,3}\.){3}\d{1,3}$'
    if not re.match(patron_ipv4, ip):
        raise ValueError(f"'{ip}' no es una dirección IP válida (formato IPv4 esperado)")
    
    partes = ip.split('.')
    for parte in partes:
        num = int(parte)
        if num < 0 or num > 255:
            raise ValueError(f"'{ip}' contiene octetos fuera de rango (0-255)")
    return True


def validar_linea_switches(linea):
    """Valida y normaliza una línea de switches.txt."""
    linea = linea.strip()
    if not linea or linea.startswith("#"):
        return None
    
    try:
        validar_ip(linea)
        return linea
    except ValueError as e:
        logger.warning(f"IP inválida ignorada: {e}")
        return None


# ============ VALIDACIÓN DE FILAS DEL DRIVER ============
def validar_filas_driver(filas, marca, ip):
    """Valida que las filas retornadas por el driver cumplan la estructura esperada."""
    if not isinstance(filas, list):
        raise ValueError(f"Driver '{marca}' retornó {type(filas).__name__} en lugar de list")
    
    if not filas:
        logger.warning(f"{ip}: Driver '{marca}' retornó lista vacía")
        return
    
    for idx, fila in enumerate(filas):
        if not isinstance(fila, list):
            raise ValueError(
                f"Driver '{marca}' retornó fila {idx} de tipo {type(fila).__name__} "
                f"en lugar de list"
            )
        
        if len(fila) != CAMPOS_ESPERADOS:
            raise ValueError(
                f"Driver '{marca}' retornó fila {idx} con {len(fila)} campos, "
                f"se esperaban {CAMPOS_ESPERADOS}. "
                f"Verifica que el último campo es 'Configuracion_Completa' (multilínea)"
            )
        
        # Validar que el campo 13 (Configuracion_Completa) no esté vacío
        if not fila[12]:  # Campo 13 (índice 12)
            logger.warning(
                f"{ip}: Interfaz {fila[3]}: Campo 'Configuracion_Completa' vacío"
            )


# ============ LOGGING THREAD-SAFE PARA PARALELISMO ============
# Lock global para sincronizar acceso al logger
log_lock = threading.Lock()

def log_seguro(mensaje, nivel="INFO"):
    """
    Escribe logs de forma thread-safe (mutex).
    Evita que múltiples threads escriban simultáneamente.
    
    Args:
        mensaje: Texto a registrar
        nivel: Nivel de log (INFO, DEBUG, WARNING, ERROR, CRITICAL)
    """
    with log_lock:
        getattr(logger, nivel.lower())(mensaje)


# ============ PROCESAMIENTO DE SWITCHES EN PARALELO ============
def procesar_switch_paralelo(ip, creds_manager, switches_dict):
    """
    Procesa UN switch (ejecutado por un thread del pool).
    Encapsula la lógica de procesamiento para ejecución paralela.
    
    Args:
        ip: IP del switch a procesar
        creds_manager: Instancia de CredentialManager
        switches_dict: Diccionario {ip: switch_obj} para acceso rápido
    
    Returns:
        Tupla: (ip, hostname, marca, filas, error)
                - Si éxito: error = None
                - Si fallo: hostname, marca, filas = None
    """
    try:
        log_seguro(f"[INICIANDO] {ip}", "DEBUG")
        
        # Obtener credenciales ESPECÍFICAS de este switch
        switch_obj = switches_dict.get(ip, {})
        usuario, password, secret = creds_manager.get_ssh_credentials(switch_obj)
        log_seguro(f"Credenciales para {ip}: user='{usuario}' pass='{password[:3]}***'", "DEBUG")
        
        # Procesar equipo (mismo código que antes)
        hostname, marca, filas = procesar_equipo(ip, usuario, password, secret)
        
        log_seguro(f"[✓ EXITOSO] {ip} ({hostname}): {len(filas)} interfaces", "INFO")
        return (ip, hostname, marca, filas, None)
        
    except Exception as e:
        log_seguro(f"[✗ ERROR] {ip}: {str(e)}", "ERROR")
        return (ip, None, None, None, e)


# ============ PROCESAMIENTO DE EQUIPOS CON REINTENTOS ============
def procesar_equipo(ip, usuario, password, secret, max_reintentos=2):
    """
    Procesa un equipo con reintentos y backoff exponencial.
    max_reintentos: número máximo de intentos (default 2, total 3)
    """
    dispositivo = {
        "device_type": "autodetect",
        "host": ip,
        "username": usuario,
        "password": password,
        "secret": secret,
        "timeout": 10,
        "conn_timeout": 10,
    }

    for intento in range(max_reintentos + 1):
        try:
            logger.debug(f"{ip}: Intento {intento + 1}/{max_reintentos + 1}")
            
            # 1. Detección automática de fabricante/SO
            guesser = SSHDetect(**dispositivo)
            device_type = guesser.autodetect()

            if not device_type:
                raise LookupError("No se pudo identificar el SO/Marca (Equipo no es Cisco o SO desconocido).")

            # 2. Carga dinámica del driver correspondiente
            driver, marca = cargar_driver(device_type)
            if not driver:
                raise LookupError(f"Detectado como '{device_type}', pero falta 'drivers/driver_{marca}.py'.")

            dispositivo["device_type"] = device_type

            # 3. Conexión y extracción
            with ConnectHandler(**dispositivo) as conn:
                if secret:
                    conn.enable()

                hostname = conn.find_prompt().replace("#", "").replace(">", "").strip()
                logger.info(f"{ip} ({hostname}): Conectado [{device_type}] -> Usando driver_{marca}.py")

                filas = driver.recolectar(conn, ip, hostname)
                
                # Validar estructura de filas retornadas
                validar_filas_driver(filas, marca, ip)
                
                logger.info(f"{ip} ({hostname}): {len(filas)} interfaces extraídas correctamente.")
                return hostname, marca.capitalize(), filas

        except (NetmikoTimeoutException, NetmikoAuthenticationException):
            # Fallos de conexión: no reintentar más
            raise
        except (LookupError, ValueError):
            # Driver no encontrado o error de validación: no reintentar
            raise
        except Exception as e:
            if intento < max_reintentos:
                espera = 2 ** intento  # Backoff: 1s, 2s, 4s
                logger.warning(f"{ip}: Error en intento {intento + 1}, reintentando en {espera}s... ({str(e)[:50]})")
                time.sleep(espera)
            else:
                raise


# ============ FORMATEO Y EXPORTACIÓN A EXCEL ============
def formatear_hoja(ws, color_cabecera="1F4E78"):
    """Aplica estilo de cabecera, autofiltro y ajusta el ancho de columnas."""
    header_fill = PatternFill(start_color=color_cabecera, end_color=color_cabecera, fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True)
    
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font

    if ws.max_row > 1:
        ws.auto_filter.ref = ws.dimensions

    for col in ws.columns:
        max_len = max(len(str(cell.value or "")) for cell in col)
        # Ajuste especial para la columna de Configuracion_Completa
        if col[0].column_letter == "M":
            ws.column_dimensions["M"].width = 60
        else:
            ws.column_dimensions[col[0].column_letter].width = min(max_len + 4, 55)


def exportar_excel(todas_las_filas, bitacora_general, lista_errores, metadata):
    """Genera archivo Excel con 4 pestañas y validación de datos."""
    wb = openpyxl.Workbook()

    # --- PESTAÑA 1: INVENTARIO DE INTERFACES (13 CAMPOS COMPLETOS) ---
    ws_inv = wb.active
    ws_inv.title = "Inventario_Interfaces"
    ws_inv.append(HEADERS_EXCEL)
    
    for fila in todas_las_filas:
        ws_inv.append(fila)
        # Habilitar salto de línea en Configuracion_Completa (columna M)
        if len(fila) >= 13:
            celda_cfg = ws_inv.cell(row=ws_inv.max_row, column=13)
            celda_cfg.alignment = Alignment(wrap_text=True, vertical="top")
    
    formatear_hoja(ws_inv, "1F4E78")

    # --- PESTAÑA 2: RESUMEN GENERAL (TODOS LOS EQUIPOS) ---
    ws_res = wb.create_sheet(title="Resumen_General")
    ws_res.append(["IP_Switch", "Hostname", "Fabricante", "Resultado", "Detalle", "Fecha_Hora"])
    for registro in bitacora_general:
        ws_res.append(registro)
    formatear_hoja(ws_res, "2E75B6")

    # --- PESTAÑA 3: EQUIPOS CON ERRORES (EXCLUSIVA PARA FALLOS) ---
    ws_err = wb.create_sheet(title="Equipos_Con_Errores")
    ws_err.append(["IP_Switch", "Categoria_Error", "Fabricante_Detectado", "Detalle_Tecnico", "Fecha_Hora"])
    
    fill_rojo = PatternFill(start_color="FCE4D6", end_color="FCE4D6", fill_type="solid")
    for err in lista_errores:
        ws_err.append(err)
        for cell in ws_err[ws_err.max_row]:
            cell.fill = fill_rojo

    formatear_hoja(ws_err, "C00000")

    # --- PESTAÑA 4: METADATA Y AUDITORÍA ---
    ws_meta = wb.create_sheet(title="Auditoria_Metadata", index=0)
    ws_meta.append(["Campo", "Valor"])
    for key, value in metadata.items():
        ws_meta.append([key, value])
    formatear_hoja(ws_meta, "70AD47")

    nombre_archivo = f"auditoria_switches_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    wb.save(nombre_archivo)
    logger.info(f"✓ Excel generado correctamente: {nombre_archivo} (4 pestañas)")
    return nombre_archivo


# ============ RESUMEN Y REPORTES ============
def imprimir_resumen_final(resumen, total_ips, tiempo_total):
    """Imprime en consola y guarda en log el balance final."""
    bloque = [
        "",
        "=" * 70,
        f"RESUMEN FINAL DE AUDITORÍA (Total equipos evaluados: {total_ips})",
        "=" * 70,
        f"[✓] Exitosos ({len(resumen['ok'])}): " + (", ".join(resumen['ok']) if resumen['ok'] else "Ninguno"),
        f"[✗] No alcanzados / Timeout ({len(resumen['timeout'])}): " + (", ".join(resumen['timeout']) if resumen['timeout'] else "Ninguno"),
        f"[✗] Credenciales incorrectas ({len(resumen['auth'])}): " + (", ".join(resumen['auth']) if resumen['auth'] else "Ninguno"),
        f"[⚠] No es Cisco / Sin driver ({len(resumen['no_driver'])}): " + (", ".join(resumen['no_driver']) if resumen['no_driver'] else "Ninguno"),
        f"[✗] Fallo en comandos / Otros ({len(resumen['comandos'])}): " + (", ".join(resumen['comandos']) if resumen['comandos'] else "Ninguno"),
        f"Tiempo total de ejecución: {tiempo_total:.2f} segundos",
        "=" * 70
    ]
    for linea in bloque:
        logger.info(linea)


# ============ FUNCIÓN PRINCIPAL ============
def main():
    """Punto de entrada del script."""
    # Procesar argumentos CLI PRIMERO (--workers, -setup, -h, etc)
    num_workers = manejar_argumentos()
    
    inicio_ejecucion = datetime.now()
    
    try:
        # Validaciones iniciales
        validar_dependencias()
        validar_estructura_proyecto()

        # Leer inventario de IPs
        logger.info("Leyendo inventario de switches...")
        ips_validas = []
        with open(SWITCHES_FILE, "r", encoding="utf-8") as f:
            for linea_num, linea in enumerate(f, 1):
                ip = validar_linea_switches(linea)
                if ip:
                    ips_validas.append(ip)
                    logger.debug(f"IP válida: {ip}")
        
        if not ips_validas:
            logger.critical("No se encontraron IPs válidas en switches.txt")
            return

        logger.info(f"Se procesarán {len(ips_validas)} IPs")

        # Cargar credenciales desde YAML
        try:
            creds_manager = CredentialManager("credenciales.yaml")
            logger.info("✓ Credenciales cargadas desde credenciales.yaml")
        except FileNotFoundError as e:
            logger.critical(f"❌ {e}")
            logger.info("   Pasos:")
            logger.info("   1. Copiar credenciales.example.yaml a credenciales.yaml")
            logger.info("   2. Editar credenciales.yaml con tus valores reales")
            logger.info("   3. NO commitear credenciales.yaml a git")
            sys.exit(1)
        except ValueError as e:
            logger.critical(f"❌ {e}")
            sys.exit(1)

        # IMPORTANTE: Crear diccionario de switches para acceso rápido
        switches_dict = {sw.get('ip'): sw for sw in creds_manager.get_switches()}
        
        logger.info(f"Se procesarán {len(ips_validas)} IPs usando {num_workers} worker(s)")

        # Inicializar estructuras de datos para resultados
        resultados = []
        bitacora_general = []
        lista_errores = []
        resumen = {
            "ok": [],
            "timeout": [],
            "auth": [],
            "no_driver": [],
            "comandos": []
        }

        # ============ PROCESAMIENTO EN PARALELO CON ThreadPoolExecutor ============
        resultados_dict = {}  # {ip: (hostname, marca, filas, error)}
        
        with ThreadPoolExecutor(max_workers=num_workers, thread_name_prefix="SwitchWorker") as executor:
            # Enviar todos los trabajos a la cola
            futures = {
                executor.submit(
                    procesar_switch_paralelo,
                    ip,
                    creds_manager,
                    switches_dict
                ): ip
                for ip in ips_validas
            }
            
            log_seguro(f"[✓ INICIADO] Procesamiento paralelo con {num_workers} workers", "INFO")
            
            # Procesar resultados conforme estén listos (pero mantener orden original)
            for future in as_completed(futures):
                ip = futures[future]
                try:
                    resultado = future.result(timeout=180)
                    resultados_dict[ip] = resultado
                except Exception as e:
                    log_seguro(f"[✗ TIMEOUT] {ip}: {str(e)}", "ERROR")
                    resultados_dict[ip] = (ip, None, None, None, e)

        # ============ RECONSTRUIR RESULTADOS EN ORDEN ORIGINAL ============
        # (Importante: mantener el orden de ips_validas para bitácora coherente)
        for ip in ips_validas:
            hora_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            log_seguro(f"[Procesando resultado] {ip}", "DEBUG")
            
            if ip not in resultados_dict:
                # No debería pasar, pero por seguridad
                msg = "No se recibió resultado del thread"
                logger.error(f"{ip}: {msg}")
                resumen["comandos"].append(ip)
                bitacora_general.append([ip, "-", "Desconocido", "ERROR", msg, hora_actual])
                lista_errores.append([ip, "Error de Procesamiento", "Desconocido", msg, hora_actual])
                continue
            
            ip_result, hostname, marca, filas, error = resultados_dict[ip]
            
            if error is None:
                # Éxito
                resultados.extend(filas)
                resumen["ok"].append(ip)
                bitacora_general.append([ip, hostname, marca, "EXITOSO", f"{len(filas)} interfaces", hora_actual])
            
            elif isinstance(error, NetmikoTimeoutException):
                msg = "Equipo no responde (Timeout / Inalcanzable)"
                resumen["timeout"].append(ip)
                bitacora_general.append([ip, "-", "-", "ERROR", msg, hora_actual])
                lista_errores.append([ip, "No Alcanzado / Timeout", "Desconocido", msg, hora_actual])
            
            elif isinstance(error, NetmikoAuthenticationException):
                msg = "Credenciales incorrectas (Usuario o clave inválidos)"
                resumen["auth"].append(ip)
                bitacora_general.append([ip, "-", "-", "ERROR", msg, hora_actual])
                lista_errores.append([ip, "Credenciales Incorrectas", "Desconocido", msg, hora_actual])
            
            elif isinstance(error, LookupError):
                msg = str(error)
                resumen["no_driver"].append(ip)
                bitacora_general.append([ip, "-", "Otra/Desconocida", "OMITIDO", msg, hora_actual])
                lista_errores.append([ip, "No es Cisco / Sin Driver", "Otra / No identificada", msg, hora_actual])
            
            else:
                msg = str(error)
                resumen["comandos"].append(ip)
                bitacora_general.append([ip, "-", "Desconocido", "ERROR", msg, hora_actual])
                lista_errores.append([ip, "Error de Procesamiento", "Desconocido", msg, hora_actual])

        # Generar reporte
        tiempo_total = (datetime.now() - inicio_ejecucion).total_seconds()
        
        metadata = {
            "Fecha/Hora Inicio": inicio_ejecucion.strftime("%Y-%m-%d %H:%M:%S"),
            "Fecha/Hora Fin": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "Tiempo Total (segundos)": f"{tiempo_total:.2f}",
            "Total Equipos Procesados": str(len(ips_validas)),
            "Equipos Exitosos": str(len(resumen['ok'])),
            "Total Interfaces Recolectadas": str(len(resultados)),
            "Versión Script": "2.0 (Mejorada)",
            "Log Archivo": os.path.basename(archivo_log)
        }

        archivo_excel = exportar_excel(resultados, bitacora_general, lista_errores, metadata)
        imprimir_resumen_final(resumen, len(ips_validas), tiempo_total)
        
        logger.info(f"Log completo guardado en: {archivo_log}")
        logger.info(f"Auditoría completada exitosamente ✓")

    except KeyboardInterrupt:
        logger.warning("\n⚠ Auditoría interrumpida por el usuario")
        sys.exit(0)
    except Exception as e:
        logger.critical(f"Error crítico en main: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
