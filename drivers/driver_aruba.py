import re
import logging

def _parsear_sh_int_brief(salida):
    """Extrae puertos y estado operativo desde 'show interface brief' de ArubaOS-CX."""
    puertos = {}
    # Ejemplo de línea:
    # 1/1/1     11      access 1GbT           yes     up                             1000    --
    patron = re.compile(
        r"^(?P<port>\d+/\d+/\d+|lag\d+)\s+"
        r"(?P<native>\d+)\s+"
        r"(?P<mode>access|trunk|routed)\s+"
        r"(?P<type>\S+)\s+"
        r"(?P<enabled>yes|no)\s+"
        r"(?P<status>up|down)\s+.*?"
        r"(?P<speed>\d+|--)\s+(?P<desc>.*)$",
        re.MULTILINE
    )

    for match in patron.finditer(salida):
        p = match.group("port")
        enabled = match.group("enabled").lower()
        status_raw = match.group("status").lower()
        speed_raw = match.group("speed")

        # Estandarizar estado operativo igual que Cisco
        if enabled == "no":
            estado = "disabled"
        elif status_raw == "up":
            estado = "connected"
        else:
            estado = "notconnect"

        velocidad = f"{speed_raw} Mb/s" if speed_raw != "--" else "auto"

        puertos[p] = {
            "status": estado,
            "native_brief": match.group("native"),
            "mode_brief": match.group("mode").capitalize(),
            "tipo": match.group("type"),
            "speed": velocidad
        }
    return puertos

def _parsear_sh_run_interfaces(salida):
    """Extrae configuración detallada y bloque completo desde 'show running-config interface'."""
    configs = {}
    bloques = re.split(r"(?=^interface\s+)", salida, flags=re.MULTILINE)

    for bloque in bloques:
        bloque_limpio = bloque.strip()
        if not bloque_limpio.startswith("interface "):
            continue

        lineas = bloque_limpio.splitlines()
        puerto = lineas[0].replace("interface ", "").strip()

        # Ignorar SVIs (interface vlan1, loopback, etc.) que no están en puertos físicos
        if puerto.lower().startswith("vlan") or puerto.lower().startswith("loopback"):
            continue

        desc = "Sin descripcion"
        modo = "Access"
        vlan_acceso = "-"
        vlan_nativa = "1"
        vlans_trunk = "-"
        seguridad = []

        for linea in lineas[1:]:
            l = linea.strip()
            if l.startswith("description "):
                desc = l.replace("description ", "", 1)
            elif l.startswith("vlan access "):
                modo = "Access"
                vlan_acceso = l.split()[-1]
            elif l.startswith("vlan trunk native "):
                modo = "Trunk"
                vlan_nativa = l.split()[-1]
            elif l.startswith("vlan trunk allowed "):
                valor = l.replace("vlan trunk allowed ", "").strip()
                vlans_trunk = "Todas" if valor.lower() == "all" else valor
            elif "admin-edge" in l:
                seguridad.append("PortFast (admin-edge)")
            elif "bpdu-guard" in l:
                seguridad.append("BPDU-Guard")
            elif "loop-protect" in l:
                seguridad.append("Loop-Protect")

        configs[puerto] = {
            "descripcion": desc,
            "modo": modo,
            "vlan_acceso": vlan_acceso,
            "vlan_nativa": vlan_nativa,
            "vlans_trunk": vlans_trunk if modo == "Trunk" else "-",
            "seguridad": ", ".join(seguridad) if seguridad else "-",
            "config_cruda": bloque_limpio
        }
    return configs

def recolectar(conn, ip, hostname):
    """Punto de entrada estándar llamado automáticamente por auditoria.py."""
    # Desactivar paginación explícitamente
    conn.send_command("no page")

    out_brief = conn.send_command("show interface brief")
    if "Invalid input" in out_brief or not out_brief.strip():
        raise ValueError("El comando 'show interface brief' no funcionó en este equipo ArubaOS-CX.")

    out_run = conn.send_command("show running-config interface")
    if "Invalid input" in out_run or not out_run.strip():
        logging.warning(f"{ip} ({hostname}): 'show running-config interface' falló, intentando 'show running-config'...")
        out_run = conn.send_command("show running-config")

    datos_brief = _parsear_sh_int_brief(out_brief)
    datos_run = _parsear_sh_run_interfaces(out_run)

    filas = []
    for puerto, st in datos_brief.items():
        cfg = datos_run.get(puerto, {})
        modo = cfg.get("modo", st["mode_brief"])
        vlan_principal = (
            f"Nativa: {cfg.get('vlan_nativa', st['native_brief'])}"
            if modo == "Trunk"
            else cfg.get("vlan_acceso", st["native_brief"])
        )

        filas.append([
            "Aruba",
            hostname,
            ip,
            puerto,
            st["status"],
            st["speed"],
            st["tipo"],
            cfg.get("descripcion", "Sin descripcion"),
            modo,
            vlan_principal,
            cfg.get("vlans_trunk", "-"),
            cfg.get("seguridad", "-"),
            cfg.get("config_cruda", f"interface {puerto}\n    ! Sin configuracion adicional")
        ])

    return filas
