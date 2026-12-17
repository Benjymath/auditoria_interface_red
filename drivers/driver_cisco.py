import re
import logging

def normalizar_interfaz(nombre):
    """Convierte 'GigabitEthernet1/0/1' en 'Gi1/0/1' para cruzar con 'sh int status'."""
    reemplazos = [
        ("TenGigabitEthernet", "Te"),
        ("TwentyFiveGigE", "Twe"),
        ("FortyGigabitEthernet", "Fo"),
        ("GigabitEthernet", "Gi"),
        ("FastEthernet", "Fa"),
        ("Port-channel", "Po")
    ]
    for largo, corto in reemplazos:
        if nombre.startswith(largo):
            return nombre.replace(largo, corto, 1)
    return nombre

def _parsear_sh_int_status(salida):
    """Extrae puertos y estado operativo desde 'show interfaces status'."""
    puertos = {}
    patron = re.compile(
        r"^(?P<port>\S+)\s+.*?\s+"
        r"(?P<status>connected|notconnect|disabled|err-disabled|inactive|monitoring)\s+"
        r"(?P<vlan>\S+)\s+(?P<duplex>\S+)\s+(?P<speed>\S+)\s*(?P<type>.*)$",
        re.MULTILINE
    )
    for match in patron.finditer(salida):
        p = match.group("port")
        puertos[p] = {
            "status": match.group("status"),
            "vlan_status": match.group("vlan"),
            "duplex": match.group("duplex"),
            "speed": match.group("speed"),
            "tipo": match.group("type").strip() or "-"
        }
    return puertos

def _parsear_sh_run_interfaces(salida):
    """Extrae configuración detallada y bloque completo desde 'show running-config | section interface'."""
    configs = {}
    bloques = re.split(r"(?=^interface\s+)", salida, flags=re.MULTILINE)

    for bloque in bloques:
        bloque_limpio = bloque.strip()
        if not bloque_limpio.startswith("interface "):
            continue
        lineas = bloque_limpio.splitlines()
        nombre_largo = lineas[0].replace("interface ", "").strip()
        nombre_corto = normalizar_interfaz(nombre_largo)

        desc = "Sin descripcion"
        modo = "Dinamico (Auto)"
        vlan_acceso = "-"
        vlan_nativa = "1"
        vlans_trunk = []
        seguridad = []

        for linea in lineas[1:]:
            l = linea.strip()
            if l.startswith("description "):
                desc = l.replace("description ", "", 1)
            elif l == "switchport mode access":
                modo = "Access"
            elif l == "switchport mode trunk":
                modo = "Trunk"
            elif l.startswith("switchport access vlan "):
                vlan_acceso = l.split()[-1]
            elif l.startswith("switchport trunk native vlan "):
                vlan_nativa = l.split()[-1]
            elif l.startswith("switchport trunk allowed vlan "):
                parte = l.replace("switchport trunk allowed vlan ", "").replace("add ", "")
                vlans_trunk.append(parte)
            elif l == "spanning-tree portfast":
                seguridad.append("PortFast")
            elif l == "spanning-tree bpduguard enable":
                seguridad.append("BPDU-Guard")
            elif l == "switchport nonegotiate":
                seguridad.append("Nonegotiate")
            elif l == "device-tracking":
                seguridad.append("Device-Tracking")

        configs[nombre_corto] = {
            "descripcion": desc,
            "modo": modo,
            "vlan_acceso": vlan_acceso,
            "vlan_nativa": vlan_nativa,
            "vlans_trunk": ",".join(vlans_trunk) if vlans_trunk else ("Todas" if modo == "Trunk" else "-"),
            "seguridad": ", ".join(seguridad) if seguridad else "-",
            "config_cruda": bloque_limpio
        }
    return configs

def recolectar(conn, ip, hostname):
    """Punto de entrada estándar llamado automáticamente por auditoria.py."""
    out_status = conn.send_command("show interfaces status")
    if "% Invalid input" in out_status or not out_status.strip():
        raise ValueError("El comando 'show interfaces status' no funcionó o no es soportado en este equipo.")

    out_run = conn.send_command("show running-config | section interface")
    if "% Invalid input" in out_run or not out_run.strip():
        logging.warning(f"{ip} ({hostname}): '| section' no soportado, usando 'show running-config' completo.")
        out_run = conn.send_command("show running-config")

    datos_status = _parsear_sh_int_status(out_status)
    datos_run = _parsear_sh_run_interfaces(out_run)

    filas = []
    for puerto, st in datos_status.items():
        cfg = datos_run.get(puerto, {})
        modo = cfg.get("modo", "Dinamico (Auto)")
        vlan_principal = f"Nativa: {cfg.get('vlan_nativa', '1')}" if modo == "Trunk" else cfg.get("vlan_acceso", st["vlan_status"])

        filas.append([
            "Cisco",
            hostname,
            ip,
            puerto,
            st["status"],
            f"{st['duplex']} / {st['speed']}",
            st["tipo"],
            cfg.get("descripcion", "Sin descripcion"),
            modo,
            vlan_principal,
            cfg.get("vlans_trunk", "-"),
            cfg.get("seguridad", "-"),
            cfg.get("config_cruda", f"interface {puerto}\n ! Sin configuracion adicional")
        ])

    return filas
