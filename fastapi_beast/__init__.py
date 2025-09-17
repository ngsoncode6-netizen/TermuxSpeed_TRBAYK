"""
FastAPI Beast - High-Performance API Processing Library
Optimized for Termux ARM64 environment
"""

__version__ = "1.0.0"
__author__ = "FastAPI Beast Team"
__description__ = "High-performance API processing library optimized for mobile environments"

from .core import AdvancedAPICache, ConnectionPoolManager, AdaptiveRateLimiter
from .utils.config import Config, ProcessingMode, config

# Main API class for simplified usage
class FastAPIBeast:
    """Main API processing engine"""
    
    def __init__(self, mode: ProcessingMode = ProcessingMode.BALANCED):
        self.mode = mode
        self.cache = AdvancedAPICache(max_size=config.get('cache_size'))
        self.connection_manager = ConnectionPoolManager()
        self.rate_limiter = AdaptiveRateLimiter(requests_per_second=config.get('rate_limit_per_second'))
    
    def request(self, url: str, method: str = 'GET', timeout=None, **kwargs):
        """Make optimized HTTP request"""
        # Simple implementation for demo
        session = self.connection_manager.get_session()
        
        # Check rate limiter
        from urllib.parse import urlparse
        domain = urlparse(url).netloc
        
        if not self.rate_limiter.acquire(domain=domain):
            raise Exception("Rate limit exceeded")
        
        # Set timeout - use provided timeout or config defaults
        if timeout is None:
            timeout = (config.get('connect_timeout'), config.get('read_timeout'))
        
        # Make request with timeout
        response = session.request(method, url, timeout=timeout, **kwargs)
        
        # Update stats
        self.connection_manager.update_stats(
            domain, 
            response.elapsed.total_seconds(), 
            response.status_code < 400
        )
        
        return response
    
    def get_stats(self):
        """Get comprehensive statistics"""
        return {
            'cache': self.cache.get_stats(),
            'connection': self.connection_manager.get_stats(),
            'rate_limiter': self.rate_limiter.get_stats()
        }

__all__ = [
    'FastAPIBeast',
    'AdvancedAPICache',
    'ConnectionPoolManager',
    'AdaptiveRateLimiter',
    'Config',
    'ProcessingMode',
    'config'
]
