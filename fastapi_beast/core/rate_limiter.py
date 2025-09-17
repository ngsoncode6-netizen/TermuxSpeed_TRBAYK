"""
Intelligent rate limiter with adaptive algorithms
"""

import time
import threading
from collections import defaultdict, deque
from typing import Dict, Any, Optional

class AdaptiveRateLimiter:
    """Adaptive rate limiter with domain-specific controls"""
    
    def __init__(self, requests_per_second: int = 100):
        self.requests_per_second = requests_per_second
        self.tokens = requests_per_second
        self.last_update = time.time()
        self.request_times = deque()
        self.adaptive_limit = requests_per_second
        self.lock = threading.Lock()
        
        # Domain-specific rate limits
        self.domain_limits = defaultdict(lambda: {
            'limit': requests_per_second,
            'tokens': requests_per_second,
            'last_update': time.time()
        })
    
    def acquire(self, domain: Optional[str] = None, priority: int = 1) -> bool:
        """Acquire token with priority and domain-specific limiting"""
        with self.lock:
            current_time = time.time()
            
            if domain:
                return self._acquire_domain_token(domain, current_time, priority)
            else:
                return self._acquire_global_token(current_time, priority)
    
    def _acquire_global_token(self, current_time: float, priority: int) -> bool:
        """Acquire global token"""
        # Refill tokens
        time_passed = current_time - self.last_update
        self.tokens = min(self.adaptive_limit, 
                         self.tokens + time_passed * self.adaptive_limit)
        self.last_update = current_time
        
        # Priority-based token allocation (higher priority = fewer tokens required)
        required_tokens = max(1, 11 - priority)
        
        if self.tokens >= required_tokens:
            self.tokens -= required_tokens
            self.request_times.append(current_time)
            
            # Keep only recent requests for monitoring
            while self.request_times and current_time - self.request_times[0] > 1:
                self.request_times.popleft()
            return True
        
        return False
    
    def _acquire_domain_token(self, domain: str, current_time: float, priority: int) -> bool:
        """Acquire domain-specific token"""
        domain_info = self.domain_limits[domain]
        
        # Refill tokens
        time_passed = current_time - domain_info['last_update']
        domain_info['tokens'] = min(domain_info['limit'],
                                  domain_info['tokens'] + time_passed * domain_info['limit'])
        domain_info['last_update'] = current_time
        
        required_tokens = max(1, 11 - priority)
        
        if domain_info['tokens'] >= required_tokens:
            domain_info['tokens'] -= required_tokens
            return True
        
        return False
    
    def adapt_rate_limit(self, success_rate: float, avg_response_time: float):
        """Adaptive rate limiting based on performance metrics"""
        if success_rate > 0.95 and avg_response_time < 1.0:
            # Increase rate limit when performing well
            self.adaptive_limit = min(self.requests_per_second * 2,
                                    self.adaptive_limit * 1.1)
        elif success_rate < 0.8 or avg_response_time > 3.0:
            # Decrease rate limit when having issues
            self.adaptive_limit = max(self.requests_per_second * 0.1,
                                    self.adaptive_limit * 0.8)
    
    def get_current_rate(self) -> float:
        """Get current effective rate limit"""
        return self.adaptive_limit
    
    def reset_domain_limits(self, domain: Optional[str] = None):
        """Reset rate limits for specific domain or all domains"""
        if domain and domain in self.domain_limits:
            self.domain_limits[domain]['tokens'] = self.domain_limits[domain]['limit']
            self.domain_limits[domain]['last_update'] = time.time()
        elif not domain:
            self.tokens = self.adaptive_limit
            self.last_update = time.time()
            for domain_info in self.domain_limits.values():
                domain_info['tokens'] = domain_info['limit']
                domain_info['last_update'] = time.time()
    
    def get_stats(self) -> Dict[str, Any]:
        """Get rate limiter statistics"""
        return {
            'global_rate': self.adaptive_limit,
            'current_tokens': self.tokens,
            'active_domains': len(self.domain_limits),
            'recent_requests': len(self.request_times)
        }
