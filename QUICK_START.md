---
# INICIO RÁPIDO: USAR EL PROYECTO CON CREDENCIALES YAML

## 🚀 En 3 pasos

### 1️⃣ Crear archivo de credenciales

```bash
# Copiar la plantilla
cp credenciales.example.yaml credenciales.yaml
```

### 2️⃣ Editar con tus valores

Abre `credenciales.yaml` y cambia:

```yaml
ssh:
  username: "tu_usuario_real"      # ← TU USUARIO SSH
  password: "tu_contraseña_real"   # ← TU CONTRASEÑA SSH
  port: 22
```

### 3️⃣ Ejecutar

```bash
python auditoria.py
```

✅ **¡LISTO!** Las credenciales se cargan automáticamente.

---

## 📋 Qué sucede

```
1. Script lee credenciales.yaml
2. Valida que el archivo sea correcto
3. Extrae usuario y contraseña
4. Se conecta a 12 switches (desde switches.txt)
5. Recolecta configuración de cada interfaz (13 campos)
6. Genera archivo Excel con 4 pestañas
7. Crea log detallado
```

---

## 🔄 Flujo Completo

```
$ python auditoria.py

2026-12-17 15:47:27 [INFO] Validando dependencias...
2026-12-17 15:47:27 [INFO] ✓ Todas las dependencias validadas
2026-12-17 15:47:27 [INFO] Validando estructura del proyecto...
2026-12-17 15:47:27 [INFO] ✓ Estructura del proyecto validada
2026-12-17 15:47:27 [INFO] Leyendo inventario de switches...
2026-12-17 15:47:27 [DEBUG] IP válida: 10.91.140.1
2026-12-17 15:47:27 [DEBUG] IP válida: 10.91.140.2
...
2026-12-17 15:47:27 [INFO] Se procesarán 12 IPs
2026-12-17 15:47:27 [INFO] ✓ Credenciales cargadas desde credenciales.yaml

[1/12] Procesando 10.91.140.1...
2026-12-17 15:47:30 [INFO] 10.91.140.1 (WSB-P1-SWITCHER-01): Conectado [cisco_ios] → Usando driver_cisco.py
2026-12-17 15:47:35 [INFO] 10.91.140.1 (WSB-P1-SWITCHER-01): 48 interfaces extraídas correctamente.

[2/12] Procesando 10.91.140.2...
...

RESUMEN FINAL DE AUDITORÍA (Total equipos evaluados: 12)
======================================================================
[✓] Exitosos (12): 10.91.140.1, 10.91.140.2, ...
[✗] No alcanzados / Timeout (0):
[✗] Credenciales incorrectas (0):
[⚠] No es Cisco / Sin driver (0):
[✗] Fallo en comandos / Otros (0):
Tiempo total de ejecución: 125.34 segundos
======================================================================

✓ Excel generado correctamente: auditoria_switches_20261217_154700.xlsx (4 pestañas)
✓ Log completo guardado en: logs/auditoria_20261217_154700.log
✓ Auditoría completada exitosamente
```

---

## 📊 Resultado: Archivo Excel

Se genera un archivo Excel con **4 pestañas**:

### 1. Inventario_Interfaces (13 columnas)
| Fabricante | Hostname | IP_Switch | Interfaz | Estado_Operativo | Duplex_Velocidad | Tipo_Medio | Descripción | Modo_Puerto | VLAN_Acceso | VLANs_Trunk | Seguridad_STP | Config_Completa |
|------------|----------|-----------|----------|------------------|------------------|-----------|-------------|-----------|-----------|-----------|-----------|-----------|
| Cisco | SWITCH-01 | 10.91.140.1 | Gi0/1 | up | 1000full | Ethernet | Link to CORE | access | 10 | - | BPDUGUARD | (config) |

### 2. Resumen_General
| IP_Switch | Hostname | Fabricante | Resultado | Detalle | Fecha_Hora |
|-----------|----------|-----------|-----------|---------|-----------|
| 10.91.140.1 | WSB-P1-SWITCHER-01 | Cisco | EXITOSO | 48 interfaces | 2026-12-17 15:47:30 |

### 3. Equipos_Con_Errores
Muestra solo equipos con problemas:
- Timeout
- Credenciales incorrectas
- Driver no encontrado
- Otros errores

### 4. Auditoria_Metadata
| Campo | Valor |
|-------|-------|
| Fecha/Hora Inicio | 2026-12-17 15:47:27 |
| Fecha/Hora Fin | 2026-12-17 15:52:32 |
| Tiempo Total | 125.34 |
| Total Equipos Procesados | 12 |
| Equipos Exitosos | 12 |

---

## 🛠️ Troubleshooting

### Error: "Archivo 'credenciales.yaml' no encontrado"

```bash
# Solución:
cp credenciales.example.yaml credenciales.yaml
```

### Error: "Falta 'ssh.username' en configuración"

Abre `credenciales.yaml` y verifica que tenga:

```yaml
ssh:
  username: "valor"    # ← Debe existir
  password: "valor"    # ← Debe existir
```

### Error: "Credenciales incorrectas"

Verifica que el usuario/contraseña sean correctos:

```bash
# Prueba manual SSH
ssh -u tu_usuario 10.91.140.1
# Si pide contraseña, está bien configurado
```

### Script funciona pero muy lento

Normal si:
- Los switches están lejanos (latencia de red)
- Algunos switches están offline (timeout de 10 seg)
- Hay muchas interfaces (recolecta 48+ por switch)

---

## 📝 Logs

Los logs se guardan en `logs/` con nombre:

```
auditoria_YYYYMMDD_HHMMSS.log
```

Ejemplo:
```
logs/auditoria_20261217_154700.log
```

Busca en el log:

```bash
# Ver solo errores
grep ERROR logs/auditoria_*.log

# Ver tiempo de ejecución
grep "tiempo total" logs/auditoria_*.log

# Ver equipos exitosos
grep "Conectado" logs/auditoria_*.log
```

---

## ✅ Verificación

Para verificar que todo está correctamente integrado:

```bash
python verificar_integracion.py

# Output:
# ✓ CredentialManager importado correctamente
# ✓ auditoria.py importa CredentialManager
# ✓ YAML válido y cargable
# ✅ VERIFICACIÓN COMPLETADA - INTEGRACIÓN CORRECTA
```

---

## 🔐 Seguridad

- ✅ `credenciales.yaml` NO se commitea (.gitignore)
- ✅ Solo `credenciales.example.yaml` está en git
- ✅ Credenciales limpiadas al finalizar script
- ✅ Enable secret es opcional

---

## 📚 Documentación Completa

Para más detalles, lee:

- **INTEGRACION_CREDENCIALES.md** - Guía detallada
- **DIAGRAMA_INTEGRACION.md** - Diagramas técnicos
- **RESUMEN_INTEGRACION.md** - Resumen ejecutivo
- **PLAN.md** - Visión general del proyecto

---

## 🎯 Próximos Pasos

✅ **Completado:**
- Cargar credenciales desde YAML
- Automatizar script (sin input interactivo)
- Generar reporte Excel
- Crear logs detallados

🔄 **Opcional (si necesitas):**
- Credenciales diferentes por equipo (ya soportado)
- Cifrado de credenciales (usar ansible-vault)
- Programar ejecución con cron
- Enviar reportes por email

---

## ⏱️ Tiempo típico de ejecución

```
12 switches × 48 interfaces/switch ≈ 576 interfaces

Tiempo: 2-5 minutos (depende de latencia de red)
- Conexión SSH: ~1-2 seg por equipo
- Recolección de datos: ~3-5 seg por equipo
- Generación de Excel: ~1-2 seg

Total aproximado: 2-3 minutos
```

---

**¿Listo para auditar?** 🚀

```bash
# 1. Crear archivo
cp credenciales.example.yaml credenciales.yaml

# 2. Editar con tus valores
nano credenciales.yaml

# 3. Ejecutar
python auditoria.py

# 4. Revisar resultados
# - auditoria_switches_*.xlsx
# - logs/auditoria_*.log
```

---

**Versión:** 1.0 | **Status:** ✅ Completado | **Fecha:** 2026-12-17
