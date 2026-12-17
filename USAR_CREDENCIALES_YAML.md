# Guía Simple: Usar credenciales.yaml

## Paso 1: Crear archivo de credenciales

```powershell
# Copiar la plantilla
Copy-Item credenciales.example.yaml credenciales.yaml

# Editar con tus valores
notepad credenciales.yaml
```

## Paso 2: Editar credenciales.yaml

**Cambiar estos valores obligatorios:**

```yaml
ssh:
  username: "tu_usuario_ssh"       # ← Cambiar aquí
  password: "tu_contraseña"        # ← Cambiar aquí
  port: 22
  timeout: 10
```

## Paso 3: Para switches con credenciales DIFERENTES

Si algún switch tiene credenciales diferentes, agrega `username` y `password` a ese switch:

```yaml
switches:
  - ip: "10.91.140.1"
    hostname: "SWITCH-01"
    type: "cisco_ios"
    # → Usa admin / tu_contraseña (por defecto)
    enabled: true
  
  - ip: "10.91.140.2"
    hostname: "SWITCH-02"
    type: "aruba_arubaos"
    username: "operator"      # ← Diferente
    password: "operator_pass" # ← Diferente
    enabled: true
```

## Paso 4: Usar en tu código

```python
from credential_manager import CredentialManager
from netmiko import ConnectHandler

creds = CredentialManager("credenciales.yaml")
switches = creds.get_switches()

for switch in switches:
    if not switch.get('enabled', True):
        continue
    
    # Obtener credenciales (por defecto o del switch)
    usuario, password, enable_secret = creds.get_ssh_credentials(switch)
    
    connection = ConnectHandler(
        device_type=switch['type'],
        host=switch['ip'],
        username=usuario,
        password=password,
        secret=enable_secret,
        timeout=10
    )
    # ... resto del código
    connection.disconnect()
```

## Proteger archivo

El archivo `credenciales.yaml` está en `.gitignore` - nunca se commitea a git.

## Estructura YAML Completa

```yaml
---
# Credenciales SSH (obligatorio)
ssh:
  username: "admin"
  password: "password123"
  port: 22
  timeout: 10

# Enable secret (opcional)
enable:
  secret: ""  # Si es diferente del password

# Lista de switches (obligatorio)
switches:
  - ip: "10.x.x.x"
    hostname: "switch-name"
    type: "cisco_ios"
    enabled: true
    # username: "optional"  # Solo si es diferente
    # password: "optional"  # Solo si es diferente

# Configuración de logging (opcional)
logging:
  level: "INFO"
  directory: "logs"
  format: "%(asctime)s [%(levelname)s] %(message)s"

# Configuración de Excel (opcional)
excel:
  output_directory: "resultados"
  columns: 13
  timestamp_format: "%Y%m%d_%H%M%S"
```

¡Listo! Archivo YAML simple sin complicaciones.

