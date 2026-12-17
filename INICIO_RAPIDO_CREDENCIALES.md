# 🚀 Inicio Rápido: Credenciales en YAML

## Tu Pregunta

**¿Cómo diferencio en el YAML equipos con credenciales diferentes?**

## Respuesta en 30 Segundos

```yaml
---
# CREDENCIALES POR DEFECTO (todos los switches usan esto)
ssh:
  username: "admin"
  password: "password123"

switches:
  # Switch 1: Usa admin / password123
  - ip: "10.91.140.1"
    hostname: "SWITCH-1"
    type: "cisco_ios"
  
  # Switch 2: Usa OTRAS credenciales
  - ip: "10.91.140.2"
    hostname: "SWITCH-2"
    type: "aruba_arubaos"
    username: "operator"      # ← Agregar esto
    password: "operator_pass" # ← Y esto
```

## Código Python

```python
from credential_manager import CredentialManager

creds = CredentialManager("credenciales.yaml")

for switch in creds.get_switches():
    # Obtiene automáticamente las credenciales correctas para cada switch
    usuario, password, enable = creds.get_ssh_credentials(switch)
    
    # Usuario será: "admin" para SWITCH-1
    # Usuario será: "operator" para SWITCH-2
```

## Listo ✓

Solo agregar 2 líneas (`username` y `password`) en cada switch que sea diferente.

Fácil, legible y sin complicaciones.

---

## Próximos pasos

Lee [USAR_CREDENCIALES_YAML.md](USAR_CREDENCIALES_YAML.md) para más detalles.

