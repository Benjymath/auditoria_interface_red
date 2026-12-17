"""
Gestor de Credenciales - Lectura YAML simple
Lee archivo YAML con credenciales

Uso:
    creds = CredentialManager("credenciales.yaml")
    usuario, password, enable_secret = creds.get_ssh_credentials(switch)
    switches = creds.get_switches()
"""

import yaml
import logging
from pathlib import Path
from typing import Tuple, List, Dict


class CredentialManager:
    """
    Gestionar credenciales desde archivo YAML simple.
    
    Estructura esperada en YAML:
        ssh:
            username: "admin"
            password: "password123"
            port: 22
        enable:
            secret: "enable_password"
        switches:
            - ip: "10.x.x.x"
              hostname: "switch-1"
              type: "cisco_ios"
              username: "admin"      # opcional, si es diferente
              password: "password123" # opcional, si es diferente
              enabled: true
    """
    
    def __init__(self, config_file: str = "credenciales.yaml"):
        """
        Inicializar gestor de credenciales.
        
        Args:
            config_file: Ruta al archivo YAML de configuración
        
        Raises:
            FileNotFoundError: Si no existe el archivo de configuración
            yaml.YAMLError: Si hay error en el YAML
        """
        self.config_file = config_file
        self.logger = logging.getLogger(__name__)
        
        if not Path(config_file).exists():
            raise FileNotFoundError(
                f"❌ Archivo '{config_file}' no encontrado\n"
                f"✓ Usa 'credenciales.example.yaml' como plantilla\n"
                f"  Renombralo a 'credenciales.yaml' y configura tus valores"
            )
        
        self.config = self._load_config()
    
    def _load_config(self) -> dict:
        """Cargar y validar archivo YAML de configuración."""
        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
            
            if not config:
                raise ValueError("Archivo YAML vacío")
            
            # Validar estructura mínima
            if 'ssh' not in config:
                raise ValueError("Falta sección 'ssh' en configuración")
            if 'username' not in config['ssh']:
                raise ValueError("Falta 'ssh.username' en configuración")
            if 'password' not in config['ssh']:
                raise ValueError("Falta 'ssh.password' en configuración")
            
            self.logger.debug(f"✓ Configuración cargada de {self.config_file}")
            return config
            
        except yaml.YAMLError as e:
            raise ValueError(f"Error en YAML: {e}")
    
    def get_ssh_credentials(self, switch: Dict = None) -> Tuple[str, str, str]:
        """
        Obtener credenciales SSH.
        
        Estrategia:
        1. Comienza con credenciales por defecto del YAML
        2. Si switch tiene username especial, lo usa (sobrescribe default)
        3. Si switch tiene password especial, lo usa (sobrescribe default)
        4. Si switch NO tiene username/password, usa los default
        
        Permite cambiar SOLO password (manteniendo default username)
        o SOLO username (manteniendo default password) o AMBOS.
        
        Args:
            switch: Diccionario del switch (opcional)
        
        Returns:
            Tupla (usuario, contraseña, enable_secret)
        """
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
        
        # Obtener enable_secret (usar password especifico si existe, sino usar password)
        if switch and 'enable_secret' in switch:
            enable_secret = switch['enable_secret']
        else:
            enable_secret = self.config.get('enable', {}).get('secret', password)
        
        if not username or not password:
            raise ValueError("❌ Credenciales SSH incompletas en YAML")
        
        return username, password, enable_secret
    
    def get_switches(self) -> List[Dict]:
        """
        Obtener lista de switches desde configuración.
        
        Returns:
            Lista de diccionarios con info de cada switch
        """
        switches = self.config.get('switches', [])
        self.logger.debug(f"✓ {len(switches)} switches cargados de configuración")
        return switches
    
    def get_switch_ips(self) -> List[str]:
        """Obtener solo lista de IPs de switches."""
        return [sw.get('ip', '') for sw in self.get_switches() if sw.get('ip')]
    
    def get_logging_config(self) -> dict:
        """Obtener configuración de logging."""
        return self.config.get('logging', {
            'level': 'INFO',
            'directory': 'logs',
            'format': '%(asctime)s [%(levelname)s] %(message)s'
        })
    
    def get_excel_config(self) -> dict:
        """Obtener configuración de Excel."""
        return self.config.get('excel', {
            'output_directory': 'resultados',
            'columns': 13
        })
    
    def get_full_config(self) -> dict:
        """Obtener configuración completa."""
        return self.config
    
    def get_switch_by_ip(self, ip: str) -> Dict:
        """
        Obtener información del switch por su IP.
        
        Args:
            ip: Dirección IP del switch a buscar
        
        Returns:
            Diccionario con la información del switch o None si no existe
        """
        switches = self.get_switches()
        for switch in switches:
            if switch.get('ip') == ip:
                return switch
        # Si no encontrado, retornar diccionario vacío
        # Esto permitirá usar credenciales por defecto
        self.logger.debug(f"⚠ Switch {ip} no encontrado en YAML, se usarán credenciales por defecto")
        return {}
