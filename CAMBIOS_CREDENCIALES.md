# Cambios en Sistema de Credenciales - Flexibilidad Implementada

## Pregunta Original
> "Solo puedo poner el password si es diferente? O igual tengo que poner username si es el mismo?"

## Respuesta
✅ **SÍ, ahora puedes poner SOLO password** (o SOLO username, o AMBOS)

---

## Cambios Realizados

### 1. `credential_manager.py` - Lógica Mejorada

#### ANTES
```python
def get_ssh_credentials(self, switch: Dict = None) -> Tuple[str, str, str]:
    # Si el switch tiene credenciales propias, usarlas
    if switch and 'username' in switch and 'password' in switch:  # <-- REQUIERE AMBOS
        username = switch['username']
        password = switch['password']
        enable_secret = switch.get('enable_secret', password)
        return username, password, enable_secret
    
    # Si no, usar por defecto
    username = self.config['ssh'].get('username', '')
    password = self.config['ssh'].get('password', '')
    enable_secret = self.config.get('enable', {}).get('secret', password)
    return username, password, enable_secret
```

**Problema:** Requería AMBOS username Y password para sobrescribir. Si solo cambiabas uno, se ignoraba.

---

#### AHORA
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
    
    # Obtener enable_secret
    if switch and 'enable_secret' in switch:
        enable_secret = switch['enable_secret']
    else:
        enable_secret = self.config.get('enable', {}).get('secret', password)
    
    return username, password, enable_secret
```

**Mejora:** Usa `if` statements SEPARADOS. Permite sobrescribir:
- ✅ SOLO username
- ✅ SOLO password
- ✅ AMBOS
- ✅ NINGUNO (usa default)

---

### 2. `credenciales.yaml` - Comentarios Mejorados

#### ANTES
```yaml
switches:
  - ip: "10.91.140.1"
    hostname: "SWITCH-01"
    type: "cisco_ios"
    enabled: true
    # username: "usuario_especifico"  # Descomentar si es diferente al default
    # password: "contraseña_especifica" # Descomentar si es diferente al default
```

**Problema:** No quedaba claro que podías descomentar SOLO uno.

---

#### AHORA
```yaml
# NOTA: Puedes cambiar SOLO password, SOLO username, o AMBOS por switch
#
# OPCIONES:
#   1. USAR CREDENCIALES POR DEFECTO (arriba):
#      - No agregar username ni password aquí
#
#   2. CAMBIAR SOLO PASSWORD (mismo username):
#      - Descomenta SOLO password
#      - username usará el default
#      Ejemplo:
#        - ip: "10.91.140.1"
#          password: "pass_especial"  # Solo esto cambia
#
#   3. CAMBIAR SOLO USERNAME (misma password):
#      - Descomenta SOLO username
#      - password usará la default
#      Ejemplo:
#        - ip: "10.91.140.2"
#          username: "admin_especial"  # Solo esto cambia

switches:
  - ip: "10.91.140.1"
    hostname: "SWITCH-01"
    type: "cisco_ios"
    enabled: true
    # username: "usuario_especifico"  # Descomenta solo si es diferente
    # password: "contraseña_especifica" # Descomenta solo si es diferente
```

**Mejora:** Instrucciones claras con ejemplos para cada caso.

---

### 3. `CREDENCIALES_GUIA.md` - Nueva Documentación

Documento nuevo con:
- Respuesta directa a la pregunta
- 4 casos de uso con ejemplos
- Tablas comparativas
- Lógica de decisión
- Validación paso a paso

---

## 4 Casos de Uso

### Caso 1: Credenciales por Defecto
```yaml
switches:
  - ip: "10.91.140.1"
    hostname: "SWITCH-01"
    enabled: true
    # (Sin cambios)
```
**Resultado:**
- username = `admin` (default)
- password = `CEWCorp2k15` (default)

---

### Caso 2: SOLO Password Diferente ✨ **TU PREGUNTA**
```yaml
switches:
  - ip: "10.91.140.2"
    hostname: "SWITCH-02"
    enabled: true
    password: "pass_especial"  # Solo esto
    # (Sin username = usa default)
```
**Resultado:**
- username = `admin` (default)
- password = `pass_especial` (especial)

**Respuesta:** NO necesitas poner username

---

### Caso 3: SOLO Username Diferente
```yaml
switches:
  - ip: "10.91.140.3"
    hostname: "SWITCH-03"
    enabled: true
    username: "operator"  # Solo esto
    # (Sin password = usa default)
```
**Resultado:**
- username = `operator` (especial)
- password = `CEWCorp2k15` (default)

**Respuesta:** NO necesitas poner password

---

### Caso 4: AMBOS Diferentes
```yaml
switches:
  - ip: "10.91.140.4"
    hostname: "SWITCH-04"
    enabled: true
    username: "netadmin"
    password: "SuperSecret123"
```
**Resultado:**
- username = `netadmin` (especial)
- password = `SuperSecret123` (especial)

---

## Tests Realizados

Todos los 4 casos fueron probados y pasaron ✅

```
Test 1: Default
  Input: sin username ni password
  Resultado: username=admin, password=CEWCorp2k15
  Status: OK

Test 2: SOLO password diferente
  Input: password="pass_especial"
  Resultado: username=admin, password=pass_especial
  Status: OK
  Validacion: username sigue siendo default

Test 3: SOLO username diferente
  Input: username="operator"
  Resultado: username=operator, password=CEWCorp2k15
  Status: OK
  Validacion: password sigue siendo default

Test 4: AMBOS diferentes
  Input: username="netadmin", password="SuperSecret123"
  Resultado: username=netadmin, password=SuperSecret123
  Status: OK
  Validacion: Ambos fueron sobrescritos
```

---

## Comparativa: ANTES vs AHORA

| Aspecto | ANTES | AHORA |
|---------|-------|-------|
| Cambiar SOLO password | ❌ Requería ambos | ✅ Funciona |
| Cambiar SOLO username | ❌ Requería ambos | ✅ Funciona |
| Cambiar AMBOS | ✅ Funciona | ✅ Funciona |
| Usar default | ✅ Funciona | ✅ Funciona |
| Flexibilidad | 2/4 casos | 4/4 casos |
| Complejidad de config | Más complicada | Más simple |

---

## Ejemplo Práctico: 12 Switches

```yaml
ssh:
  username: "admin"              # Default para 8 switches
  password: "Main@2024"          # Default para 8 switches

switches:
  # Switches 1-7: Usan default completo
  - ip: "10.91.140.1"
    hostname: "SWITCH-01"
    enabled: true
  
  - ip: "10.91.140.2"
    hostname: "SWITCH-02"
    enabled: true
  
  # ... (más switches iguales)
  
  # Switch 8: Password diferente
  - ip: "10.91.140.8"
    hostname: "SWITCH-08"
    enabled: true
    password: "ArubaProd@24"      # SOLO password
    # username = admin (default)
  
  # Switch 9: Username diferente
  - ip: "10.91.140.11"
    hostname: "SWITCH-09"
    enabled: true
    username: "netops"            # SOLO username
    # password = Main@2024 (default)
  
  # Switch 11: Ambos diferentes
  - ip: "10.91.140.13"
    hostname: "SWITCH-11"
    enabled: true
    username: "operator"
    password: "Op3r@t0r2024"
```

---

## Lógica Interna

```python
# Paso 1: Comenzar con default
username = "admin"
password = "CEWCorp2k15"

# Paso 2: Si switch tiene username, sobrescribir
if 'username' in switch:
    username = switch['username']

# Paso 3: Si switch tiene password, sobrescribir
if 'password' in switch:
    password = switch['password']

# Resultado
return username, password, enable_secret
```

**Clave:** Los `if` statements son INDEPENDIENTES. Permite cambiar uno sin afectar el otro.

---

## Checklist de Uso

```
Antes de agregar credenciales especiales:

□ ¿El switch tiene SOLO password diferente?
  → Agregar SOLO: password: "..."
  
□ ¿El switch tiene SOLO username diferente?
  → Agregar SOLO: username: "..."
  
□ ¿El switch tiene AMBOS diferentes?
  → Agregar AMBOS: username: "..." y password: "..."
  
□ ¿El switch es igual al default?
  → NO agregar nada (dejar sin username/password)
```

---

## Documentación Relacionada

- **[CREDENCIALES_GUIA.md](./CREDENCIALES_GUIA.md)** - Guía completa
- **[QUICK_START.md](./QUICK_START.md)** - 3 pasos para empezar
- **[SETUP_CREDENCIALES.md](./SETUP_CREDENCIALES.md)** - Automatización con -setup
- **[credential_manager.py](./credential_manager.py)** - Código fuente

---

## Resumen

✅ **Problema:** Necesitabas agregar AMBOS username y password aunque solo uno fuera diferente.

✅ **Solución:** Ahora puedes cambiar SOLO lo que sea diferente:
- Cambiar SOLO password
- Cambiar SOLO username
- Cambiar AMBOS
- Usar default sin cambios

✅ **Status:** Implementado, probado y documentado.

---

## Próximas Acciones

1. Edita `credenciales.yaml`
2. Para cada switch decide qué cambiar (si algo)
3. Guarda el archivo
4. Ejecuta: `python auditoria.py`
