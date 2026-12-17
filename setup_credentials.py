#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Setup de Credenciales: Genera credenciales.yaml desde switches.txt
Uso: python auditoria.py -setup
     python auditoria.py -users
"""

import os
import sys
import io
from pathlib import Path

# Configurar encoding UTF-8 en Windows
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')


def leer_switches_txt(archivo_switches):
    """Lee IPs válidas desde switches.txt"""
    ips = []
    try:
        with open(archivo_switches, 'r', encoding='utf-8') as f:
            for linea in f:
                linea = linea.strip()
                # Ignorar líneas vacías y comentarios
                if linea and not linea.startswith('#'):
                    ips.append(linea)
        return ips
    except FileNotFoundError:
        print(f"❌ Error: No se encontró {archivo_switches}")
        return []


def generar_estructura_yaml(ips_list):
    """Genera la estructura YAML para credenciales.yaml desde lista de IPs"""
    
    # Encabezado con instrucciones
    yaml_lines = [
        "---",
        "# Configuración de Auditoría de Interfaces de Red",
        "# GENERADO AUTOMÁTICAMENTE POR: python auditoria.py -setup",
        "# INSTRUCCIONES:",
        "# 1. Editar las credenciales SSH por defecto abajo",
        "# 2. Si algunos equipos tienen credenciales diferentes, agregar username/password en ese switch",
        "# 3. Guardar este archivo",
        "# 4. Ejecutar: python auditoria.py",
        "",
        "# ============================================================================",
        "# CREDENCIALES POR DEFECTO (aplica a todos los switches)",
        "# ============================================================================",
        "ssh:",
        '  username: "admin"              # CAMBIAR: Tu usuario SSH real',
        '  password: "password123"         # CAMBIAR: Tu contraseña SSH real',
        '  port: 22                        # Puerto SSH (normalmente 22)',
        '  timeout: 10                     # Timeout en segundos',
        "",
        "# Enable secret (si es necesario)",
        "enable:",
        '  secret: ""                      # Dejar vacío si es igual a password',
        "",
        "# ============================================================================",
        "# LISTA DE SWITCHES A AUDITAR",
        "# ============================================================================",
        "# NOTA: Si un switch tiene credenciales diferentes, agregar los campos:",
        "#   username: \"usuario_especifico\"  # (opcional) Usuario solo para este switch",
        "#   password: \"contraseña_especifica\" # (opcional) Contraseña solo para este switch",
        "# EJEMPLO:",
        "#   - ip: \"10.91.140.1\"",
        "#     hostname: \"SWITCH-01\"",
        "#     type: \"cisco_ios\"",
        "#     enabled: true",
        "#     username: \"admin_especial\"     # Solo para este switch",
        "#     password: \"pass_especial\"      # Solo para este switch",
        "",
        "switches:",
    ]
    
    # Agregar cada IP como switch
    for idx, ip in enumerate(ips_list, 1):
        # Inferir tipo de equipo (cisco u aruba) alternadamente
        device_type = "cisco_ios" if idx % 2 == 1 else "aruba_arubaos"
        hostname = f"SWITCH-{idx:02d}"
        
        yaml_lines.extend([
            f'  - ip: "{ip}"',
            f'    hostname: "{hostname}"',
            f'    type: "{device_type}"',
            '    enabled: true',
            '    # username: "usuario_especifico"  # Descomentar si es diferente al default',
            '    # password: "contraseña_especifica" # Descomentar si es diferente al default',
        ])
    
    # Agregar configuración de logging y excel
    yaml_lines.extend([
        "",
        "# ============================================================================",
        "# CONFIGURACIÓN DE LOGGING",
        "# ============================================================================",
        "logging:",
        '  level: "INFO"',
        '  directory: "logs"',
        '  format: "%(asctime)s [%(levelname)s] %(message)s"',
        "",
        "# ============================================================================",
        "# CONFIGURACIÓN DE EXCEL",
        "# ============================================================================",
        "excel:",
        '  output_directory: "resultados"',
        '  columns: 13',
        '  timestamp_format: "%Y%m%d_%H%M%S"',
    ])
    
    return "\n".join(yaml_lines)


def setup_credenciales(base_dir="."):
    """
    Setup principal: Lee switches.txt y genera credenciales.yaml
    
    Args:
        base_dir: Directorio base del proyecto
    
    Returns:
        bool: True si se creó/actualizó correctamente, False si no fue necesario
    """
    switches_file = os.path.join(base_dir, "switches.txt")
    creds_file = os.path.join(base_dir, "credenciales.yaml")
    
    print("\n" + "="*70)
    print("SETUP: Generador de credenciales.yaml desde switches.txt")
    print("="*70)
    
    # Verificar si credenciales.yaml ya existe y tiene contenido
    creds_existe = os.path.isfile(creds_file)
    creds_vacio = False
    
    if creds_existe:
        tamaño = os.path.getsize(creds_file)
        creds_vacio = tamaño < 100  # Considerar vacío si tiene menos de 100 bytes
        
        if not creds_vacio:
            print("\n⚠️  ADVERTENCIA: credenciales.yaml ya existe y tiene contenido")
            print(f"   Archivo: {creds_file}")
            print(f"   Tamaño: {tamaño} bytes")
            respuesta = input("\n¿Deseas sobrescribir el archivo existente? (s/n): ").strip().lower()
            if respuesta != 's':
                print("❌ Operación cancelada. Archivo no fue modificado.")
                return False
            print("✓ Sobrescribiendo archivo...")
        else:
            print(f"✓ Archivo {creds_file} existe pero está vacío")
    else:
        print(f"✓ Archivo {creds_file} no existe, se creará nuevo")
    
    # Leer IPs desde switches.txt
    print(f"\nLeyendo IPs desde {switches_file}...")
    ips = leer_switches_txt(switches_file)
    
    if not ips:
        print(f"❌ Error: No se encontraron IPs válidas en {switches_file}")
        return False
    
    print(f"✓ Se encontraron {len(ips)} IPs:")
    for ip in ips:
        print(f"  • {ip}")
    
    # Generar contenido YAML
    print(f"\nGenerando estructura YAML...")
    yaml_content = generar_estructura_yaml(ips)
    
    # Guardar archivo
    try:
        with open(creds_file, 'w', encoding='utf-8') as f:
            f.write(yaml_content)
        print(f"✓ Archivo {creds_file} creado/actualizado correctamente")
    except Exception as e:
        print(f"❌ Error al escribir archivo: {e}")
        return False
    
    # Mostrar instrucciones finales
    print("\n" + "="*70)
    print("PRÓXIMOS PASOS:")
    print("="*70)
    print(f"\n1. Editar: {creds_file}")
    print("   - Cambiar 'admin' por tu usuario SSH real")
    print("   - Cambiar 'password123' por tu contraseña SSH real")
    print("   - Si un equipo tiene credenciales diferentes:")
    print("     Descomentar y editar username/password en ese switch")
    print("\n2. Ejecutar auditoría:")
    print("   $ python auditoria.py")
    print("\n3. Generar reporte:")
    print("   - auditoria_switches_*.xlsx")
    print("   - logs/auditoria_*.log")
    print("="*70)
    
    return True


if __name__ == "__main__":
    # Ejecutar setup si se llama directamente
    base_dir = os.path.dirname(os.path.abspath(__file__))
    success = setup_credenciales(base_dir)
    sys.exit(0 if success else 1)
