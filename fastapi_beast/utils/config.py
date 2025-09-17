"""
Configuration module for FastAPI Beast
Optimized for Termux ARM64 environment
"""

import os
from enum import Enum
from typing import Dict, Any, Optional

# Environment detection
IS_TERMUX = os.path.exists('/data/data/com.termux') or 'TERMUX_VERSION' in os.environ
IS_ARM64 = 'aarch64' in os.uname().machine.lower() or 'arm64' in os.uname().machine.lower()

# Default API configuration optimized for mobile/ARM64
DEFAULT_CONFIG = {
    'max_connections': 100 if IS_TERMUX else 200,
    'max_concurrent_requests': 50 if IS_TERMUX else 100,
    'connection_pool_size': 25 if IS_TERMUX else 50,
    'keep_alive_timeout': 30,
    'read_timeout': 10,
    'connect_timeout': 5,
    'retry_attempts': 3 if IS_TERMUX else 5,
    'backoff_factor': 0.1,
    'rate_limit_per_second': 500 if IS_TERMUX else 1000,
    'dns_cache_ttl': 3600,
    'tcp_keepalive': True,
    'http2_enabled': True,
    'memory_limit': '256MB' if IS_TERMUX else '512MB',
    'cache_size': 5000 if IS_TERMUX else 10000
}

class ProcessingMode(Enum):
    """API processing modes"""
    LIGHTNING = "lightning"
    BALANCED = "balanced"
    STEALTH = "stealth"
    AGGRESSIVE = "aggressive"

class Config:
    """Configuration manager"""
    
    def __init__(self, custom_config: Optional[Dict[str, Any]] = None):
        self._config = DEFAULT_CONFIG.copy()
        if custom_config:
            self._config.update(custom_config)
    
    def get(self, key: str, default=None):
        """Get configuration value"""
        return self._config.get(key, default)
    
    def set(self, key: str, value: Any):
        """Set configuration value"""
        self._config[key] = value
    
    def update(self, config: Dict[str, Any]):
        """Update multiple configuration values"""
        self._config.update(config)
    
    @property
    def is_termux(self) -> bool:
        """Check if running in Termux environment"""
        return IS_TERMUX
    
    @property
    def is_arm64(self) -> bool:
        """Check if running on ARM64 architecture"""
        return IS_ARM64
    
    def to_dict(self) -> Dict[str, Any]:
        """Get all configuration as dictionary"""
        return self._config.copy()

# Global configuration instance
config = Config()