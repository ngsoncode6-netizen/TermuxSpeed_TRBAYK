"""
Connection pool manager optimized for high-performance API requests
"""

import time
import socket
from collections import defaultdict
from typing import Dict, Any, Optional
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from ..utils.config import config

class ConnectionPoolManager:
    """Optimized connection pool manager"""
    
    def __init__(self):
        self.pools: Dict[str, Dict[str, Any]] = {}
        self.dns_cache: Dict[str, tuple] = {}
        self.connection_stats = defaultdict(int)
        
        # Configure requests session
        self.session = requests.Session()
        self._configure_session()
    
    def _configure_session(self):
        """Configure session with maximum optimization"""
        # Retry strategy
        retry_strategy = Retry(
            total=config.get('retry_attempts'),
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["HEAD", "GET", "OPTIONS", "POST", "PUT", "DELETE"],
            backoff_factor=config.get('backoff_factor')
        )
        
        # HTTP Adapter with connection pooling
        adapter = HTTPAdapter(
            pool_connections=config.get('connection_pool_size'),
            pool_maxsize=config.get('max_connections'),
            max_retries=retry_strategy,
            pool_block=False
        )
        
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)
        
        # Default headers optimized for mobile
        self.session.headers.update({
            'User-Agent': 'FastAPI-Beast/1.0 (High-Performance-Client)',
            'Accept-Encoding': 'gzip, deflate, br',
            'Accept': '*/*',
            'Connection': 'keep-alive',
            'Keep-Alive': f'timeout={config.get("keep_alive_timeout")}'
        })
    
    def get_pool(self, domain: str) -> Dict[str, Any]:
        """Get or create connection pool for domain"""
        if domain not in self.pools:
            self.pools[domain] = {
                'created': time.time(),
                'requests_count': 0,
                'success_rate': 1.0,
                'avg_response_time': 0.5,
                'last_used': time.time()
            }
        
        self.pools[domain]['last_used'] = time.time()
        return self.pools[domain]
    
    def update_stats(self, domain: str, response_time: float, success: bool):
        """Update connection statistics"""
        pool = self.get_pool(domain)
        pool['requests_count'] += 1
        
        # Update average response time with exponential smoothing
        alpha = 0.1  # Smoothing factor
        pool['avg_response_time'] = (
            pool['avg_response_time'] * (1 - alpha) + 
            response_time * alpha
        )
        
        # Update success rate with exponential smoothing
        if success:
            pool['success_rate'] = pool['success_rate'] * 0.99 + 0.01
        else:
            pool['success_rate'] = pool['success_rate'] * 0.99
        
        self.connection_stats[f'{domain}_total'] += 1
        if success:
            self.connection_stats[f'{domain}_success'] += 1
    
    def dns_resolve(self, domain: str) -> str:
        """DNS resolution with caching"""
        if domain in self.dns_cache:
            cached_ip, timestamp = self.dns_cache[domain]
            if time.time() - timestamp < config.get('dns_cache_ttl'):
                return cached_ip
        
        try:
            ip = socket.gethostbyname(domain)
            self.dns_cache[domain] = (ip, time.time())
            return ip
        except Exception:
            return domain
    
    def cleanup_old_pools(self, max_age: int = 3600):
        """Clean up old unused connection pools"""
        current_time = time.time()
        domains_to_remove = []
        
        for domain, pool in self.pools.items():
            if current_time - pool['last_used'] > max_age:
                domains_to_remove.append(domain)
        
        for domain in domains_to_remove:
            del self.pools[domain]
    
    def get_session(self) -> requests.Session:
        """Get configured session"""
        return self.session
    
    def get_stats(self) -> Dict[str, Any]:
        """Get connection statistics"""
        return {
            'active_pools': len(self.pools),
            'dns_cache_size': len(self.dns_cache),
            'connection_stats': dict(self.connection_stats),
            'pools_info': {
                domain: {
                    'requests': pool['requests_count'],
                    'success_rate': pool['success_rate'],
                    'avg_response_time': pool['avg_response_time'],
                    'age': time.time() - pool['created']
                }
                for domain, pool in self.pools.items()
            }
        }