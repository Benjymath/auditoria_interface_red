---
# INTEGRACIÓN DE CREDENCIALES EN auditoria.py

## ✅ COMPLETADO

El archivo `auditoria.py` ahora carga credenciales automáticamente desde YAML.

---

## 📋 Pasos para usar

### 1️⃣ Crear archivo de credenciales

```bash
# Copiar la plantilla de ejemplo
cp credenciales.example.yaml credenciales.yaml
```

### 2️⃣ Editar credenciales.yaml

Abre `credenciales.yaml` y actualiza tus valores reales:

```yaml
ssh:
  username: "tu_usuario_real"      # Tu usuario SSH
  password: "tu_contraseña_real"   # Tu contraseña SSH
  port: 22
  timeout: 10

enable:
  secret: "enable_password"  # Si es diferente a password, o dejar vacío

# Mantén la lista de switches como está
switches:
  - ip: "10.91.140.1"
    hostname: "WSB-P1-SWITCHER-01"
    type: "cisco_ios"
    enabled: true
  # ... más switches
```

### 3️⃣ Ejecutar auditoria.py

```bash
python auditoria.py
```

**Ya no pide usuario/contraseña interactivamente** ✓

---

## 🔄 Cambios realizados en auditoria.py

### ANTES (Interactivo)
```python
usuario = input("\n👤 Usuario SSH: ")
password = getpass("🔑 Contraseña SSH: ")
secret = getpass("🔐 Enable secret (Enter si no aplica): ")
```

### AHORA (Desde YAML)
```python
from credential_manager import CredentialManager

try:
    creds_manager = CredentialManager("credenciales.yaml")
    usuario, password, secret = creds_manager.get_ssh_credentials()
    logger.info("✓ Credenciales cargadas desde credenciales.yaml")
except FileNotFoundError as e:
    logger.critical(f"❌ {e}")
    # ... instrucciones de setup
    sys.exit(1)
```

---

## 🛡️ Seguridad

- `credenciales.yaml` está en `.gitignore` → NO se commitea nunca
- `credenciales.example.yaml` está permitido → Puedes compartir la plantilla
- Las credenciales se cargan al inicio y se limpian al finalizar

---

## 📁 Estructura YAML

```yaml
ssh:
  username: string    # Usuario SSH
  password: string    # Contraseña SSH
  port: int          # Puerto (default 22)
  timeout: int       # Timeout en segundos

enable:
  secret: string     # Enable secret (opcional)

switches:
  - ip: string       # IP del switch
    hostname: string # Nombre del switch
    type: string     # Tipo (cisco_ios, aruba_arubaos, etc)
    enabled: bool    # Si está activo
    # Estos dos son opcionales si quieres credenciales diferentes:
    username: string # Usuario específico para este switch
    password: string # Contraseña específica para este switch
```

---

## ✨ Ventajas

✅ No requiere input interactivo  
✅ Fácil de automatizar (cron, scripts batch, etc)  
✅ Credenciales centralizadas en un archivo  
✅ Compatible con auditorías sin atención  
✅ Seguro (credenciales en .gitignore)  

---

## ⚠️ Próximas mejoras (opcional)

Si necesitas:
- **Credenciales diferentes por equipo**: Ya está en la estructura YAML (campos `username` y `password` por switch)
- **Cifrado de credenciales**: Usar `ansible-vault` o similar (mencionado en PLAN.md)
- **Cargar IPs desde YAML en lugar de switches.txt**: Ya está disponible en CredentialManager

---

## 📝 Logs

El archivo de log muestra:

```
2026-12-17 15:47:27,852 [INFO] ✓ Credenciales cargadas desde credenciales.yaml
```

Si hay error:

```
❌ Archivo 'credenciales.yaml' no encontrado
   Pasos:
   1. Copiar credenciales.example.yaml a credenciales.yaml
   2. Editar credenciales.yaml con tus valores reales
   3. NO commitear credenciales.yaml a git
```

---

## 🔧 Troubleshooting

### "Archivo 'credenciales.yaml' no encontrado"
→ Ejecuta: `cp credenciales.example.yaml credenciales.yaml`

### "Falta sección 'ssh' en configuración"
→ Verifica que el YAML tiene la estructura correcta

### "Falta 'ssh.username' en configuración"
→ Edita credenciales.yaml y añade el username

---

**Status:** ✅ Completado y funcional
