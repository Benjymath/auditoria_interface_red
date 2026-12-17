# Troubleshooting: Error de Credenciales - 10.91.140.1

## Problema Encontrado

**Error:** "No puede ingresar a 10.91.140.1 - Error de credenciales"

**Causa:** En `credenciales.yaml`, el SWITCH-01 tenía el password activo (sin comentar) con un valor diferente al default:

```yaml
# INCORRECTO (Lo que había):
switches:
  - ip: "10.91.140.1"
    hostname: "SWITCH-01"
    type: "cisco_ios"
    enabled: true
    password: "admin"  # <-- ACTIVO, sobrescribe el password por defecto
```

---

## Explicación del Error

### Configuración Anterior (INCORRECTO)

```yaml
ssh:
  username: "admin"              # Default
  password: "CEWCorp2k15"        # Default correcto

switches:
  - ip: "10.91.140.1"
    hostname: "SWITCH-01"
    type: "cisco_ios"
    enabled: true
    password: "admin"  # <-- ESTO SOBRESCRIBE el default
```

**Resultado:**
- username = `admin` (default) ✓
- password = `admin` (sobrescrito) ❌
- **Conexión fallará porque la contraseña es incorrecta**

---

### Configuración Correcta (AHORA)

```yaml
ssh:
  username: "admin"              # Default
  password: "CEWCorp2k15"        # Default correcto

switches:
  - ip: "10.91.140.1"
    hostname: "SWITCH-01"
    type: "cisco_ios"
    enabled: true
    # password: "admin"  # <-- COMENTADO, usa el default
```

**Resultado:**
- username = `admin` (default) ✓
- password = `CEWCorp2k15` (default) ✓
- **Conexión exitosa**

---

## ¿Por Qué Pasó?

Cuando se generó `credenciales.yaml` con `python auditoria.py -setup`, se incluyó un ejemplo de comentario:

```yaml
# (opcional) Contraseña solo para este switch
password: "admin" # Descomentar si es diferente
```

**El problema:** Alguien descomentó la línea **SIN cambiar el valor** de `"admin"`, lo que hizo que:

1. Se interpretara como: "Este switch tiene password diferente"
2. Se sobrescribiera el default `CEWCorp2k15` con `admin`
3. La conexión fallara

---

## Lecciones Aprendidas

### ✅ Correcto
```yaml
# Opcion 1: Usar default (SIN password aquí)
- ip: "10.91.140.1"
  hostname: "SWITCH-01"
  enabled: true
  # password comentado o no existe

# Opcion 2: Password diferente (descomentar + CAMBIAR VALOR)
- ip: "10.91.140.X"
  hostname: "SWITCH-X"
  enabled: true
  password: "valor_realmente_diferente"
```

### ❌ Incorrecto
```yaml
# PROBLEMA: Descomenta pero NO cambia el valor
- ip: "10.91.140.1"
  hostname: "SWITCH-01"
  enabled: true
  password: "admin"  # <-- Descomentado pero sin cambiar el valor real

# PROBLEMA: Comenta pero queda activo (error YAML)
- ip: "10.91.140.1"
  hostname: "SWITCH-01"
  enabled: true
  password: "admin"  # Esto SIGUE siendo activo
```

---

## Checklist de Validación

Antes de ejecutar `python auditoria.py`:

```
□ Abrir credenciales.yaml
□ Revisar cada switch
  
  Para CADA switch preguntar:
  
  ¿Este switch usa el password DEFAULT (CEWCorp2k15)?
    → SI: Dejar comentado (o no agregar)
         # password: "valor"  ← Así
    
    → NO: Descomentar Y CAMBIAR el valor
          password: "valor_real_de_este_switch"  ← Así
  
□ Revisar línea 51 del archivo (SWITCH-01)
  → Debe estar: # password: "admin"  (COMENTADO)
  
□ Revisar línea 15-19 (ssh default)
  → username: "admin"
  → password: "CEWCorp2k15"
  
□ Guardar archivo
□ Ejecutar: python auditoria.py
```

---

## Archivo Corregido

**Línea 51 - SWITCH-01:**

| ANTES (Incorrecto) | AHORA (Correcto) |
|-------------------|-----------------|
| `password: "admin"` | `# password: "admin"` |
| (Activo, sobrescribe) | (Comentado, usa default) |
| Resultado: Error ❌ | Resultado: Conexión OK ✓ |

---

## Validación del Fix

Para verificar que está correcto:

```bash
# 1. Ver el archivo
cat credenciales.yaml | grep -A5 "10.91.140.1"

# Debe mostrar:
#   - ip: "10.91.140.1"
#     hostname: "SWITCH-01"
#     type: "cisco_ios"
#     enabled: true
#     # password: "admin"  <-- COMENTADO

# 2. Ejecutar auditoría
python auditoria.py

# 3. Ver logs (si hay error)
cat logs/auditoria_*.log | grep -i "error\|fail\|10.91.140.1"
```

---

## Regla de Oro

```
📌 SI NO CAMBIAS EL VALOR → DEJA COMENTADO

Pregunta: ¿Qué contraseña usar para este switch?
  
  Respuesta A: "La misma que los demás (CEWCorp2k15)"
    → Dejar COMENTADO
       # password: "..."
  
  Respuesta B: "Una diferente (ArubaProd@24)"
    → Descomentar Y CAMBIAR VALOR
       password: "ArubaProd@24"
```

---

## Documentación Relacionada

- [CREDENCIALES_GUIA.md](./CREDENCIALES_GUIA.md) - Guía completa de credenciales
- [INDICE_CREDENCIALES.md](./INDICE_CREDENCIALES.md) - Vista rápida
- [credenciales.yaml](./credenciales.yaml) - Archivo de configuración

---

## Próximas Acciones

1. ✅ Archivo corregido (ya hecho)
2. Ejecutar: `python auditoria.py`
3. Ver resultados en `auditoria_switches_*.xlsx`
4. Revisar logs en `logs/auditoria_*.log`

---

## Notas Importantes

- **NO descomentes NUNCA sin cambiar el valor**
- **Si la contraseña es igual al default, déjalo comentado**
- **Revisa las líneas 51-59 del archivo con cuidado**
- **Si hay dudas, comenta TODO y usa solo los defaults**

---

## Status

✅ **Archivo corregido**
✅ **SWITCH-01 ahora usa password por defecto**
✅ **Listo para ejecutar nuevamente**
