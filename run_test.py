#!/usr/bin/env python3
"""
Script para ejecutar auditoria.py con credenciales de prueba
Útil para validar el flujo sin credenciales SSH reales
"""

import subprocess
import sys
import os

# Cambiar al directorio del proyecto
project_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(project_dir)

# Credenciales de prueba (estas fallarán en SSH pero permiten validar el flujo)
test_input = """testuser
testpass
testsecret
"""

print("=" * 60)
print("Ejecutando auditoria.py con credenciales de prueba...")
print("=" * 60)
print("(Este script fallaará en la conexión SSH, pero valida el flujo)")
print()

# Ejecutar el script con entrada simulada
process = subprocess.Popen(
    [sys.executable, 'auditoria.py'],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    text=True,
    encoding='utf-8'
)

# Proporcionar entrada y capturar salida
output, _ = process.communicate(input=test_input, timeout=60)

# Mostrar salida
print(output)

print()
print("=" * 60)
print(f"Proceso terminó con código: {process.returncode}")
print("=" * 60)

sys.exit(process.returncode)
