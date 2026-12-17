# Índice Rápido - Credenciales Flexibles

## Tu Pregunta ✨
> "¿Solo puedo poner el password si es diferente? ¿O igual tengo que poner username si es el mismo?"

## Respuesta Rápida ⚡
**SÍ, puedes poner SOLO password**

```yaml
- ip: "10.91.140.X"
  password: "nuevo_pass"  # Solo esto
  # username = admin (default)
```

---

## 4 Opciones

| Opción | Código | Resultado |
|--------|--------|-----------|
| **Default** | (nada) | username=admin, password=default |
| **SOLO password** ✨ | `password: "X"` | username=admin, password=X |
| **SOLO username** | `username: "Y"` | username=Y, password=default |
| **AMBOS** | `username: "Y"` y `password: "X"` | username=Y, password=X |

---

## Documentos

### Para Responder tu Pregunta Ahora
- 📄 **[CREDENCIALES_GUIA.md](./CREDENCIALES_GUIA.md)** ← Lee esto primero
  - Respuesta directa con ejemplos
  - 4 casos de uso
  - Lógica de decisión

### Para Entender los Cambios
- 📄 **[CAMBIOS_CREDENCIALES.md](./CAMBIOS_CREDENCIALES.md)**
  - Qué cambió en el código
  - Antes vs Ahora
  - Tests realizados

### Para Empezar Rápido
- 📄 **[QUICK_START.md](./QUICK_START.md)** (3 pasos, 5 minutos)
- 📄 **[SETUP_CREDENCIALES.md](./SETUP_CREDENCIALES.md)** (flag -setup)

---

## Código Relevante

**Archivo:** `credential_manager.py` - Método `get_ssh_credentials()`

Lógica nueva:
```python
# Comienza con default
username = "admin"
password = "CEWCorp2k15"

# Sobrescribe SOLO lo que esté definido
if 'username' in switch:
    username = switch['username']
if 'password' in switch:
    password = switch['password']
```

---

## Checklist de Uso

```
Para cada switch que sea diferente:

□ ¿SOLO password diferente?
  → Agregar SOLO: password: "..."

□ ¿SOLO username diferente?
  → Agregar SOLO: username: "..."

□ ¿AMBOS diferentes?
  → Agregar AMBOS: username + password

□ ¿Igual al default?
  → NO agregar nada
```

---

## Ejemplos Prácticos

### Ejemplo 1: Switch con password especial
```yaml
switches:
  - ip: "10.91.140.8"
    hostname: "SWITCH-08"
    enabled: true
    password: "ArubaProd@24"      # Solo password
    # username = admin (default)
```

### Ejemplo 2: Switch con username especial
```yaml
switches:
  - ip: "10.91.140.11"
    hostname: "SWITCH-09"
    enabled: true
    username: "netops"            # Solo username
    # password = CEWCorp2k15 (default)
```

### Ejemplo 3: Switch con ambos diferentes
```yaml
switches:
  - ip: "10.91.140.13"
    hostname: "SWITCH-11"
    enabled: true
    username: "operator"
    password: "Op3r@t0r2024"
```

---

## Tests (Todos Pasaron ✅)

```
Test 1: Default
  PASS: username=admin, password=CEWCorp2k15

Test 2: SOLO password diferente
  PASS: username=admin, password=pass_especial
  Validacion: username mantuvo default

Test 3: SOLO username diferente
  PASS: username=operator, password=CEWCorp2k15
  Validacion: password mantuvo default

Test 4: AMBOS diferentes
  PASS: username=netadmin, password=SuperSecret123
```

---

## Próximas Acciones

1. Lee [CREDENCIALES_GUIA.md](./CREDENCIALES_GUIA.md)
2. Edita `credenciales.yaml`
3. Para cada switch, agrega SOLO lo que sea diferente
4. Guarda
5. Ejecuta: `python auditoria.py`

---

## Status

✅ Implementado
✅ Probado (4 casos)
✅ Documentado
✅ Listo para usar

---

## Resumen

| Aspecto | ANTES | AHORA |
|---------|-------|-------|
| Cambiar SOLO password | ❌ | ✅ |
| Cambiar SOLO username | ❌ | ✅ |
| Cambiar AMBOS | ✅ | ✅ |
| Usar default | ✅ | ✅ |
| Flexibilidad | 2/4 | 4/4 |

**Conclusión:** Ahora es 100% flexible. Puedes cambiar SOLO lo que necesites.
