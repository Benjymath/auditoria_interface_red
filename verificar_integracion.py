#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script de verificación: Integración de credenciales en auditoria.py
Verifica que las credenciales se cargan correctamente desde YAML
"""

import os
import sys
import io
from pathlib import Path

# Configurar encoding UTF-8 en Windows
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# Agregar directorio actual al path
sys.path.insert(0, str(Path(__file__).parent))

def verificar_estructura():
    """Verifica que la estructura del proyecto es correcta."""
    print("\n" + "="*70)
    print("VERIFICACIÓN DE INTEGRACIÓN DE CREDENCIALES")
    print("="*70)
    
    base_dir = Path(__file__).parent
    
    # 1. Verificar archivos necesarios
    print("\n1️⃣  Verificando archivos necesarios...")
    archivos_necesarios = {
        "auditoria.py": "Script principal",
        "credential_manager.py": "Gestor de credenciales",
        "credenciales.example.yaml": "Plantilla de credenciales",
        "credenciales.yaml": "Archivo de credenciales (creado por usuario)"
    }
    
    for archivo, descripcion in archivos_necesarios.items():
        ruta = base_dir / archivo
        existe = ruta.exists()
        emoji = "✓" if existe else "✗"
        estado = "OK" if existe else "FALTA"
        print(f"   {emoji} {archivo:30} - {estado:5} ({descripcion})")
    
    # 2. Verificar que credential_manager se puede importar
    print("\n2️⃣  Verificando importación de credential_manager...")
    try:
        from credential_manager import CredentialManager
        print("   ✓ CredentialManager importado correctamente")
    except ImportError as e:
        print(f"   ✗ Error al importar: {e}")
        return False
    
    # 3. Verificar que auditoria.py importa CredentialManager
    print("\n3️⃣  Verificando que auditoria.py importa CredentialManager...")
    with open(base_dir / "auditoria.py", "r", encoding="utf-8") as f:
        contenido = f.read()
        if "from credential_manager import CredentialManager" in contenido:
            print("   ✓ auditoria.py importa CredentialManager")
        else:
            print("   ✗ auditoria.py NO importa CredentialManager")
            return False
    
    # 4. Verificar que auditoria.py usa CredentialManager
    print("\n4️⃣  Verificando que auditoria.py usa CredentialManager...")
    if 'CredentialManager("credenciales.yaml")' in contenido:
        print("   ✓ auditoria.py instancia CredentialManager")
    else:
        print("   ✗ auditoria.py NO instancia CredentialManager")
        return False
    
    # 5. Verificar que NO pide input interactivo de credenciales
    print("\n5️⃣  Verificando que NO pide credenciales interactivamente...")
    lineas_problem = []
    for i, linea in enumerate(contenido.split('\n'), 1):
        if 'input("' in linea and "Usuario SSH" in linea:
            lineas_problem.append((i, "input() de Usuario SSH"))
        if 'getpass("' in linea and "Contraseña SSH" in linea:
            lineas_problem.append((i, "getpass() de Contraseña SSH"))
    
    if lineas_problem:
        print("   ✗ Encontradas solicitudes interactivas:")
        for linea_num, desc in lineas_problem:
            print(f"      - Línea {linea_num}: {desc}")
        return False
    else:
        print("   ✓ NO hay solicitudes interactivas de credenciales")
    
    # 6. Verificar YAML
    print("\n6️⃣  Verificando archivo credenciales.yaml...")
    try:
        from credential_manager import CredentialManager
        creds = CredentialManager("credenciales.yaml")
        usuario, password, secret = creds.get_ssh_credentials()
        print(f"   ✓ YAML válido y cargable")
        print(f"      - Usuario: {usuario}")
        print(f"      - Contraseña: {'*' * len(password)}")
        print(f"      - Enable secret: {'(no especificado)' if not secret else '**censored**'}")
        
        # Verificar lista de switches
        switches = creds.get_switches()
        print(f"      - Switches configurados: {len(switches)}")
        for sw in switches[:2]:
            print(f"         • {sw.get('ip')} - {sw.get('hostname')}")
        if len(switches) > 2:
            print(f"         ... y {len(switches)-2} más")
            
    except FileNotFoundError:
        print("   ⚠️  credenciales.yaml NO existe (ESPERADO si es primera vez)")
        print("      → Crear: cp credenciales.example.yaml credenciales.yaml")
    except Exception as e:
        print(f"   ✗ Error al cargar YAML: {e}")
        return False
    
    # 7. Verificar .gitignore
    print("\n7️⃣  Verificando .gitignore...")
    gitignore = base_dir / ".gitignore"
    if gitignore.exists():
        with open(gitignore, "r", encoding="utf-8") as f:
            gitignore_content = f.read()
            if "credenciales.yaml" in gitignore_content:
                print("   ✓ credenciales.yaml está en .gitignore")
            else:
                print("   ✗ credenciales.yaml NO está en .gitignore")
                return False
    
    print("\n" + "="*70)
    print("✅ VERIFICACIÓN COMPLETADA - INTEGRACIÓN CORRECTA")
    print("="*70)
    return True


if __name__ == "__main__":
    try:
        exito = verificar_estructura()
        sys.exit(0 if exito else 1)
    except Exception as e:
        print(f"\n❌ Error durante verificación: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
