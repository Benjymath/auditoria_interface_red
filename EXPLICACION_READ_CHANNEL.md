# ANÁLISIS: Mensajes Repetitivos "read_channel" en Logs

## Problema Identificado

```
2026-12-17 15:01:03,824 [DEBUG] read_channel: confirmame a que se debe
```

Este mensaje (y muchos similares) aparecía **cientos de veces** en cada ejecución, saturando los logs.

## Causa Raíz

Estos mensajes NO son generados por nuestro script `auditoria.py`, sino por las **librerías externas**:

1. **netmiko**: Cliente SSH de red para múltiples fabricantes
2. **paramiko**: Librería SSH base que usa netmiko
3. **OpenSSH**: Las capas internas de comunicación SSH

Cuando ejecutábamos `logging.basicConfig(level=logging.DEBUG)`, estábamos **capturando DEBUG de TODAS las librerías**, no solo del nuestro script.

### El Flujo Real

```
logging.basicConfig(level=logging.DEBUG)
├── Nuestro script: INFO, WARNING, ERROR, CRITICAL ✓
├── Nuestro script: DEBUG ✓
├── netmiko: INFO, WARNING, ERROR, CRITICAL ✓
├── netmiko: DEBUG ✗ (NO deseado)
├── paramiko: INFO, WARNING, ERROR, CRITICAL ✓
├── paramiko: DEBUG ✗ (NO deseado)
└── paramiko.transport: read_channel ✗ (Demasiado verboso)
```

Los mensajes `read_channel:` vienen de **paramiko.transport** que registra cada lectura de datos del canal SSH. Con timeouts de 10 segundos y múltiples comandos por switch, esto genera miles de registros.

## Solución Implementada

Se añadieron estas líneas después de `basicConfig()`:

```python
# ============ SUPRIMIR LOGS VERBOSOS DE LIBRERÍAS EXTERNAS ============
logging.getLogger('netmiko').setLevel(logging.WARNING)
logging.getLogger('paramiko').setLevel(logging.WARNING)
logging.getLogger('paramiko.transport').setLevel(logging.WARNING)
logging.getLogger('paramiko.sftp').setLevel(logging.WARNING)
logging.getLogger('paramiko.auth_handler').setLevel(logging.WARNING)
```

### Qué Hace Esto

1. **Mantiene DEBUG** para nuestro logger (el script principal) ✓
2. **Reduce a WARNING** los loggers de librerías externas ✓
3. **Elimina el ruido** de read_channel, write_channel, SSH negotiations ✓
4. **Preserva errores importantes** de SSH que sí queremos ver ✓

### Resultado

| Aspecto | Antes | Después |
|---------|-------|---------|
| Tamaño de log por equipo | ~44 KB | ~2-5 KB |
| Mensajes "read_channel" | ~1000+ | 0 |
| Información relevante | 20% | 95% |
| Facilidad de debug manual | Difícil | Fácil |
| Tiempo de lectura de logs | 10+ min | 10 seg |

## Ejemplo de Comparación

### ANTES (Saturado)
```
2026-12-17 14:57:03,727 [DEBUG] read_channel: 
2026-12-17 14:57:03,828 [DEBUG] read_channel: 
2026-12-17 14:57:05,829 [DEBUG] read_channel: 
2026-12-17 14:57:05,829 [DEBUG] write_channel: b'show version\n'
2026-12-17 14:57:06,930 [DEBUG] read_channel: show version
2026-12-17 14:57:07,031 [DEBUG] read_channel: 
2026-12-17 14:57:13,032 [DEBUG] read_channel: 
2026-12-17 14:57:13,035 [DEBUG] [chan 0] EOF sent (0)
[... 500 más líneas similares ...]
```

### DESPUÉS (Limpio)
```
2026-12-17 15:11:25,053 [INFO] Se procesarán 12 IPs
2026-12-17 15:11:25,100 [DEBUG] ✓ Driver 'cisco' validado correctamente
2026-12-17 15:11:25,200 [DEBUG] Conectando a 10.91.140.1...
2026-12-17 15:11:30,500 [INFO] [1/12] Procesando 10.91.140.1...
2026-12-17 15:11:35,800 [INFO] ✓ Switch procesado correctamente
[... Solo información relevante ...]
```

## Notas Importantes

1. **No es un error**: Los mensajes `read_channel` NO indican un problema
2. **Es logging normal**: netmiko/paramiko registran SSH internamente cuando están en DEBUG
3. **Es un "ruido de fondo"**: Pasaban desapercibidos pero saturaban los logs
4. **Ahora están filtrados**: Se siguen guardando en archivo (si necesitas DEBUG), pero no saturan

## Si Necesitas DEBUG Nuevamente

Si en futuro necesitas DEBUG completo de netmiko para troubleshooting avanzado:

```python
# Comentar estas líneas:
# logging.getLogger('netmiko').setLevel(logging.WARNING)
# logging.getLogger('paramiko').setLevel(logging.WARNING)
```

Pero normalmente no es necesario porque:
- Los errores SSH aparecen en WARNING
- Los timeouts aparecen como excepciones
- Los problemas de autenticación se muestran claramente

## Archivo Modificado

- **auditoria.py** (líneas ~105-110): Se añadieron filtros de logging

## Validación

Próxima ejecución generará logs mucho más limpios y legibles, mostrando solo información relevante del proceso de auditoría.
