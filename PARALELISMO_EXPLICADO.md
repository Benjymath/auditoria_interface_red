# 🚀 Paralelismo en Auditoría de Interfaces
## Estrategias de Encolamiento y Ejecución Paralela

---

## 📊 PROBLEMA ACTUAL
```
Tiempo actual (SECUENCIAL - 12 switches):
  10.91.140.1  → 13 seg ✓
  10.91.140.2  → 22 seg ✓
  10.91.140.3  → 23 seg ✓
  10.91.140.4  → 23 seg ✓
  ... (continúa)
  
  TOTAL: ~4-5 minutos ⏱
  
  Problema: Mientras un switch se conecta, los otros esperan (CPU ocioso)
```

---

## ✅ SOLUCIÓN: THREADING CON QUEUE + LOGGING SINCRONIZADO

### Opción A: ThreadPoolExecutor (RECOMENDADA)
**Mejores características:**
- ✓ Simple de implementar
- ✓ Control automático de threads
- ✓ Max workers configurable (ej: 4 threads simultáneos)
- ✓ Logging thread-safe con locks
- ✓ Fácil de debuggear

**Flujo:**
```
              COLA DE SWITCHES
              ┌─────────────────┐
              │ 10.91.140.1     │
              │ 10.91.140.2     │
              │ 10.91.140.3     │ ← Encola todos
              │ 10.91.140.4     │
              │ 10.91.140.5     │
              └─────────────────┘
                      ↓
      ┌───────────────┼───────────────┐
      ↓               ↓               ↓
  THREAD 1        THREAD 2        THREAD 3
  Procesa         Procesa         Procesa
  10.91.140.1     10.91.140.2     10.91.140.3
      ↓               ↓               ↓
  LOGGER (Lock)
  Escribe logs ordenados en archivo (mutex)
```

**Tiempo estimado:** 4 switches en paralelo → ~1.5 minutos ⚡

---

### Opción B: multiprocessing.Pool
**Para si tuvieras operaciones CPU-intensivas:**
- ✗ Más complejo
- ✗ Problemas de serialización de objetos
- ✓ Para operaciones CPU (aquí no es caso, es I/O)

**NO es ideal aquí** porque:
- Nuestro bottleneck es SSH (I/O blocking), no CPU
- Threading es más ligero
- Los procesos no comparten memoria

---

### Opción C: AsyncIO (async/await)
**Para si el código fuera async-first:**
- ✗ Requeriría reescribir conectores SSH
- ✗ Netmiko no tiene soporte async nativo
- ✓ Futuro: cuando Netmiko tenga async

**NO aplicable ahora** porque netmiko usa threading interno.

---

## 🎯 ESTRATEGIA ELEGIDA: ThreadPoolExecutor

### Componentes

#### 1. **Encola de trabajos**
```python
from concurrent.futures import ThreadPoolExecutor
from queue import Queue

# Crear pool de 4 workers
executor = ThreadPoolExecutor(max_workers=4, thread_name_prefix="Worker")

# Enviar trabajos
futures = []
for ip in ips_validas:
    future = executor.submit(procesar_switch_paralelo, ip, creds_manager)
    futures.append(future)

# Esperar a que terminen (preserva orden)
resultados = [f.result() for f in futures]
```

#### 2. **Logging Thread-Safe**
```python
import threading

# Lock para sincronizar escritura de logs
log_lock = threading.Lock()

def log_seguro(mensaje, nivel="INFO"):
    with log_lock:
        logger.log(nivel, mensaje)
```

#### 3. **Manejo de Resultados en Orden**
```python
# futures mantiene el orden original
for idx, future in enumerate(futures):
    try:
        hostname, marca, filas = future.result(timeout=120)
        # Procesar resultado ordenadamente
        resultados.extend(filas)
        bitacora.append([ip_original[idx], hostname, marca, "OK", ...])
    except Exception as e:
        # Manejar error manteniendo orden
        bitacora.append([ip_original[idx], "-", "-", "ERROR", str(e), ...])
```

---

## 📋 COMPARATIVA DE TIEMPOS

### Escenario: 12 switches, 15-50 seg c/u

```
SECUENCIAL (Actual):
  Total: ~180 segundos (3 minutos)
  
  10.91.140.1  ░░░░░░░░░░░░░░░░░░ 15 seg
  10.91.140.2  ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░ 30 seg
  10.91.140.3  ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░ 45 seg
  ...etc
  
  Tiempo real: Suma de todos


PARALELO (4 workers):
  Total: ~90 segundos (1.5 minutos) ⚡⚡
  
  Timeline (ms):
  0-15s:   W1[10.91.140.1] W2[10.91.140.2] W3[10.91.140.3] W4[10.91.140.4]
  15-30s:  W1[10.91.140.5] W2[10.91.140.6] W3[10.91.140.7] W4[10.91.140.8]
  30-45s:  W1[10.91.140.11] W2[10.91.140.12] W3[10.91.140.13] W4[10.91.140.14]
  
  Resultado: 50% del tiempo original ⚡


PARALELO (8 workers):
  Total: ~60 segundos (1 minuto)
  
  Pero CUIDADO:
  - 8 conexiones SSH simultáneas
  - Puede sobrecargar switches/red
  - Recomendado: máximo 4-6 workers
```

---

## 🔧 ESTRUCTURA DE CÓDIGO

```python
# auditoria.py modificado

from concurrent.futures import ThreadPoolExecutor, as_completed
import threading

# 1. LOCK para logging sincronizado
log_lock = threading.Lock()

def log_seguro(mensaje, nivel="INFO"):
    """Escribe logs de forma thread-safe"""
    with log_lock:
        getattr(logger, nivel.lower())(mensaje)

# 2. FUNCIÓN PARA PROCESAR UN SWITCH (reutilizable)
def procesar_switch_paralelo(ip, creds_manager, switches_dict):
    """
    Procesa UN switch (ejecutado por un thread)
    
    Args:
        ip: IP del switch
        creds_manager: Instancia de CredentialManager
        switches_dict: Diccionario de switches por IP
    
    Returns:
        (ip, hostname, marca, filas, error)
    """
    try:
        log_seguro(f"[INICIANDO] {ip}")
        
        switch_obj = switches_dict.get(ip)
        usuario, password, secret = creds_manager.get_ssh_credentials(switch_obj)
        
        # Procesar equipo (mismo código que antes)
        hostname, marca, filas = procesar_equipo(ip, usuario, password, secret)
        
        log_seguro(f"[✓ EXITOSO] {ip} ({hostname}): {len(filas)} interfaces")
        return (ip, hostname, marca, filas, None)
        
    except Exception as e:
        log_seguro(f"[✗ ERROR] {ip}: {str(e)}", nivel="ERROR")
        return (ip, None, None, [], e)

# 3. FUNCIÓN PRINCIPAL CON PARALELISMO
def main():
    # ... código previo igual ...
    
    # NUEVO: Crear diccionario de switches por IP para acceso rápido
    switches_dict = {sw.get('ip'): sw for sw in creds_manager.get_switches()}
    
    # NUEVO: ThreadPoolExecutor con 4 workers
    with ThreadPoolExecutor(max_workers=4, thread_name_prefix="SwitchWorker") as executor:
        
        # Enviar todos los trabajos a la cola
        futures = {
            executor.submit(
                procesar_switch_paralelo, 
                ip, 
                creds_manager,
                switches_dict
            ): ip 
            for ip in ips_validas
        }
        
        # Procesar resultados conforme estén listos (pero mantener orden)
        resultados_dict = {}
        for future in as_completed(futures):
            ip = futures[future]
            ip, hostname, marca, filas, error = future.result()
            resultados_dict[ip] = (hostname, marca, filas, error)
        
        # IMPORTANTE: Reconstruir resultados en orden original
        for ip in ips_validas:
            hostname, marca, filas, error = resultados_dict[ip]
            
            if error:
                # Manejar error
                if isinstance(error, NetmikoAuthenticationException):
                    resumen['auth'].append(ip)
                elif isinstance(error, NetmikoTimeoutException):
                    resumen['timeout'].append(ip)
                # ...
            else:
                # Éxito
                resultados.extend(filas)
                resumen['ok'].append(ip)
    
    # ... resto del código igual ...
```

---

## 🎓 VENTAJAS DEL ENFOQUE

| Aspecto | Secuencial | Paralelo (4 threads) |
|---------|-----------|-------------------|
| Tiempo | 180 seg | 90 seg ⚡ |
| Logs | Naturales | Sincronizados |
| CPU | Bajo | Bajo (I/O wait) |
| Conexiones SSH | 1 | 4 simultáneas |
| Complejidad | Simple | Media |
| Debuggeable | ✓ Fácil | ✓ Fácil (con locks) |

---

## ⚠️ CONSIDERACIONES

### 1. **Número de workers recomendados**
```
- 2-4 workers: Seguro, baja carga de red
- 4-6 workers: Óptimo (balance velocidad/carga)
- 8+ workers: Riesgo de sobrecargar switches/firewalls
```

### 2. **Logs ordenados**
```
SIN sincronización (CAÓTICO):
  [WORKER-3] Conectando 10.91.140.3...
  [WORKER-1] Conectando 10.91.140.1...
  [WORKER-2] ✓ 10.91.140.2 (52 interfaces)
  [WORKER-1] ✓ 10.91.140.1 (33 interfaces)
  [WORKER-3] ✓ 10.91.140.3 (52 interfaces)

CON LOCK (ORDENADO):
  [SwitchWorker-1] Conectando 10.91.140.1...
  [SwitchWorker-2] Conectando 10.91.140.2...
  [SwitchWorker-1] ✓ 10.91.140.1 (33 interfaces)
  [SwitchWorker-3] Conectando 10.91.140.3...
  [SwitchWorker-2] ✓ 10.91.140.2 (52 interfaces)
  [SwitchWorker-3] ✓ 10.91.140.3 (52 interfaces)
```

### 3. **Excepciones y timeouts**
```python
# El executor maneja excepciones correctamente:
try:
    resultado = future.result(timeout=120)  # Espera máx 120 seg
except TimeoutError:
    # El thread no terminó en 120 seg
    log_seguro(f"TIMEOUT: {ip} tardó demasiado", nivel="ERROR")
except Exception as e:
    # Captura excepciones del thread
    log_seguro(f"ERROR en {ip}: {e}", nivel="ERROR")
```

---

## 🎯 PRÓXIMOS PASOS

1. **Implementar ThreadPoolExecutor** con lock en logger
2. **Agregar métrica de tiempo** para comparar secuencial vs paralelo
3. **Configurar número de workers** (default: 4)
4. **Opción CLI:** `python auditoria.py --workers 6`
5. **Mantener retrocompatibilidad** con ejecución secuencial si es necesario

---

## ❓ PREGUNTAS CLAVE

**¿Qué quieres?**
1. ✓ Implementar paralelismo (4 workers por defecto)
2. ✓ Mantener logs legibles (con locks)
3. ✓ Preservar orden de resultados en Excel
4. ✓ Poder ajustar número de workers

**¿Debo empezar ya?** Solo dime "sí" y lo hago.
