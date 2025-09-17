"""
FastAPI Beast Core Module
High-performance API processing components
"""

from .cache import AdvancedAPICache
from .connection import ConnectionPoolManager
from .rate_limiter import AdaptiveRateLimiter

__all__ = [
    'AdvancedAPICache',
    'ConnectionPoolManager', 
    'AdaptiveRateLimiter'
]
