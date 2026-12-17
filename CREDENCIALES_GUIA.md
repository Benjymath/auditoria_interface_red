# Guía: Cómo Configurar Credenciales por Switch

## Pregunta
> "¿Solo puedo poner el password si solo el password es diferente? ¿O igual tengo que poner username si es el mismo?"

## Respuesta: **SÍ, puedes poner SOLO password**

✅ **FLEXIBLE**: Puedes cambiar:
- **SOLO password** (mantiene username por defecto)
- **SOLO username** (mantiene password por defecto)
- **AMBOS** (username y password diferentes)

---

## Estructura del YAML

```yaml
ssh:
  username: "admin"              # CREDENCIAL POR DEFECTO
  password: "CEWCorp2k15"        # CREDENCIAL POR DEFECTO
  port: 22
  timeout: 10

switches:
  - ip: "10.91.140.1"
    hostname: "SWITCH-01"
    # Opción: Cambiar SOLO password
    password: "pass_especial"
    
  - ip: "10.91.140.2"
    hostname: "SWITCH-02"
    # Opción: Cambiar SOLO username
    username: "admin_especial"
    
  - ip: "10.91.140.3"
    hostname: "SWITCH-03"
    # Opción: Cambiar AMBOS
    username: "root"
    password: "securepass123"
    
  - ip: "10.91.140.4"
    hostname: "SWITCH-04"
    # Opción: NO agregar nada = usa credenciales por defecto
```

---

## Casos de Uso

### Caso 1: SOLO cambiar password para un switch

```yaml
  - ip: "10.91.140.5"
    hostname: "SWITCH-05"
    type: "cisco_ios"
    enabled: true
    password: "diferent_password"  # ← SOLO ESTO
    # username: NO lo agreguemos = usa default "admin"
```

**Resultado:**
- ✅ username: `admin` (por defecto)
- ✅ password: `diferent_password` (especial)

---

### Caso 2: SOLO cambiar username para un switch

```yaml
  - ip: "10.91.140.6"
    hostname: "SWITCH-06"
    type: "aruba_arubaos"
    enabled: true
    username: "operator"  # ← SOLO ESTO
    # password: NO lo agreguemos = usa default "CEWCorp2k15"
```

**Resultado:**
- ✅ username: `operator` (especial)
- ✅ password: `CEWCorp2k15` (por defecto)

---

### Caso 3: Cambiar AMBOS

```yaml
  - ip: "10.91.140.7"
    hostname: "SWITCH-07"
    type: "cisco_ios"
    enabled: true
    username: "netadmin"      # ← ESPECIAL
    password: "Super@Pass99"  # ← ESPECIAL
```

**Resultado:**
- ✅ username: `netadmin` (especial)
- ✅ password: `Super@Pass99` (especial)

---

### Caso 4: Usar credenciales por defecto (NO agregar nada)

```yaml
  - ip: "10.91.140.8"
    hostname: "SWITCH-08"
    type: "aruba_arubaos"
    enabled: true
    # Sin username ni password = usa todos los default
```

**Resultado:**
- ✅ username: `admin` (por defecto)
- ✅ password: `CEWCorp2k15` (por defecto)

---

## Lógica de Decisión

```
¿Tiene credenciales especiales este switch?

├─ SOLO password diferente?
│  └─ Poner: password: "nuevo_pass"
│     (username usará el default)
│
├─ SOLO username diferente?
│  └─ Poner: username: "nuevo_user"
│     (password usará el default)
│
├─ AMBOS diferentes?
│  └─ Poner: username: "nuevo_user"
│            password: "nuevo_pass"
│
└─ IGUALES al default?
   └─ NO poner nada
      (Usa los default del top)
```

---

## Ejemplos Prácticos

### Escenario Real: 12 switches con diferentes credenciales

```yaml
ssh:
  username: "admin"              # Default para 8 switches
  password: "Main@2024"          # Default para 8 switches

switches:
  # Switches 1-7 y 10: Usan default
  - ip: "10.91.140.1"
    hostname: "SWITCH-01"
    type: "cisco_ios"
    enabled: true
    # Sin cambios = admin / Main@2024

  # Switch 8: Tiene password diferente
  - ip: "10.91.140.8"
    hostname: "SWITCH-08"
    type: "aruba_arubaos"
    enabled: true
    password: "ArubaProd@24"  # Solo esto cambia
    # username sigue siendo "admin"

  # Switch 9: Tiene usuario diferente
  - ip: "10.91.140.11"
    hostname: "SWITCH-09"
    type: "cisco_ios"
    enabled: true
    username: "netops"  # Solo esto cambia
    # password sigue siendo "Main@2024"

  # Switch 11: Tiene AMBOS diferentes
  - ip: "10.91.140.13"
    hostname: "SWITCH-11"
    type: "cisco_ios"
    enabled: true
    username: "operator"
    password: "Op3r@t0r2024"
```

---

## Código Interno (Cómo Funciona)

El archivo `credential_manager.py` implementa la lógica:

```python
def get_ssh_credentials(self, switch: Dict = None) -> Tuple[str, str, str]:
    # Comenzar con credenciales por defecto
    username = self.config['ssh'].get('username', '')
    password = self.config['ssh'].get('password', '')
    
    # Si el switch tiene credenciales propias, sobrescribir lo que sea diferente
    if switch:
        # Solo username es diferente
        if 'username' in switch:
            username = switch['username']
        
        # Solo password es diferente
        if 'password' in switch:
            password = switch['password']
    
    # Retornar (username, password, enable_secret)
    return username, password, enable_secret
```

**Clave:** Usa `if 'username' in switch` y `if 'password' in switch` por separado.
Esto permite cambiar SOLO lo que esté definido en el switch.

---

## Checklist Rápido

```
ANTES de agregar credenciales especiales al switch:

□ ¿Verificaste que el default NO funciona?
□ ¿El switch tiene SOLO password diferente?
  → Agregar SOLO: password: "..."
□ ¿El switch tiene SOLO username diferente?
  → Agregar SOLO: username: "..."
□ ¿El switch tiene AMBOS diferentes?
  → Agregar AMBOS: username: "..." Y password: "..."
□ ¿El switch es igual al default?
  → NO agregar nada (dejar sin username/password)
```

---

## Validación

Después de editar `credenciales.yaml`, ejecuta:

```bash
python auditoria.py -h
```

Si hay error YAML, verás el error inmediatamente.
Si no hay error, estás listo para:

```bash
python auditoria.py
```

---

## Resumen

| Scenario | Agregar | Resultado |
|----------|---------|-----------|
| Password diferente | `password: "X"` | username=default, password=X |
| Username diferente | `username: "Y"` | username=Y, password=default |
| Ambos diferentes | `username: "Y"` y `password: "X"` | username=Y, password=X |
| Igual al default | Nada | username=default, password=default |

✅ **¡Ahora es flexible!**
