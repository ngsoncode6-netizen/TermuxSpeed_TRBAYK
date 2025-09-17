"""
Multi-level cache system with prediction capabilities
Optimized for high-performance API caching
"""

import time
import threading
import pickle
import zlib
from collections import defaultdict, deque
from typing import Optional, Any, Dict, List
import weakref

class AdvancedAPICache:
    """Advanced multi-level cache system with predictive capabilities"""
    
    def __init__(self, max_size: int = 10000, ttl: int = 3600):
        self.max_size = max_size
        self.ttl = ttl
        
        # Multi-level cache structure
        self.hot_cache: Dict[str, tuple] = {}  # Frequently accessed
        self.warm_cache: Dict[str, tuple] = {} # Recently accessed
        self.cold_cache: Dict[str, tuple] = {} # Compressed storage
        
        self.access_pattern = defaultdict(list)
        self.cache_stats = defaultdict(int)
        
        # Background cache manager
        self._cache_manager_thread = None
        self._running = True
        self._start_cache_manager()
    
    def _start_cache_manager(self):
        """Start background thread for cache management"""
        def cache_manager():
            while self._running:
                try:
                    self._manage_cache_levels()
                    self._predict_cache_needs()
                    time.sleep(30)
                except Exception:
                    continue
        
        self._cache_manager_thread = threading.Thread(target=cache_manager, daemon=True)
        self._cache_manager_thread.start()
    
    def get(self, key: str) -> Optional[Any]:
        """Retrieve from cache with prediction"""
        current_time = time.time()
        
        # Check hot cache first
        if key in self.hot_cache:
            data, timestamp = self.hot_cache[key]
            if current_time - timestamp <= self.ttl:
                self.cache_stats['hot_hits'] += 1
                self._record_access(key)
                return data
            else:
                del self.hot_cache[key]
        
        # Check warm cache
        if key in self.warm_cache:
            data, timestamp = self.warm_cache[key]
            if current_time - timestamp <= self.ttl:
                # Promote to hot cache
                self.hot_cache[key] = (data, timestamp)
                del self.warm_cache[key]
                self.cache_stats['warm_hits'] += 1
                self._record_access(key)
                return data
            else:
                del self.warm_cache[key]
        
        # Check cold cache
        if key in self.cold_cache:
            compressed_data, timestamp = self.cold_cache[key]
            if current_time - timestamp <= self.ttl:
                try:
                    data = pickle.loads(zlib.decompress(compressed_data))
                    # Promote to warm cache
                    self.warm_cache[key] = (data, timestamp)
                    del self.cold_cache[key]
                    self.cache_stats['cold_hits'] += 1
                    self._record_access(key)
                    return data
                except Exception:
                    del self.cold_cache[key]
        
        self.cache_stats['misses'] += 1
        return None
    
    def put(self, key: str, data: Any, priority: int = 1):
        """Store in cache with priority"""
        current_time = time.time()
        
        # Always start in hot cache for new data
        self.hot_cache[key] = (data, current_time)
        self._record_access(key)
        
        # Manage cache size
        if len(self.hot_cache) > self.max_size // 3:
            self._manage_cache_levels()
    
    def _record_access(self, key: str):
        """Record access patterns for prediction"""
        self.access_pattern[key].append(time.time())
        # Keep only recent accesses
        if len(self.access_pattern[key]) > 100:
            self.access_pattern[key] = self.access_pattern[key][-50:]
    
    def _manage_cache_levels(self):
        """Manage cache levels and promote/demote items"""
        # Move from hot to warm
        if len(self.hot_cache) > self.max_size // 3:
            items_to_move = sorted(self.hot_cache.items(), 
                                 key=lambda x: len(self.access_pattern.get(x[0], [])))
            
            for key, value in items_to_move[:len(items_to_move)//2]:
                self.warm_cache[key] = value
                del self.hot_cache[key]
        
        # Move from warm to cold
        if len(self.warm_cache) > self.max_size // 3:
            items_to_move = sorted(self.warm_cache.items(),
                                 key=lambda x: x[1][1])  # Sort by timestamp
            
            for key, (data, timestamp) in items_to_move[:len(items_to_move)//2]:
                try:
                    compressed = zlib.compress(pickle.dumps(data))
                    self.cold_cache[key] = (compressed, timestamp)
                    del self.warm_cache[key]
                except Exception:
                    del self.warm_cache[key]
        
        # Remove old cold cache items
        if len(self.cold_cache) > self.max_size // 3:
            current_time = time.time()
            old_keys = [k for k, (_, timestamp) in self.cold_cache.items()
                       if current_time - timestamp > self.ttl]
            for key in old_keys:
                del self.cold_cache[key]
    
    def _predict_cache_needs(self):
        """Predictive cache management based on access patterns"""
        current_time = time.time()
        
        for key, accesses in self.access_pattern.items():
            if len(accesses) >= 3:
                # Calculate access frequency
                recent_accesses = [t for t in accesses if current_time - t < 3600]
                if len(recent_accesses) >= 2:
                    intervals = [recent_accesses[i] - recent_accesses[i-1] 
                               for i in range(1, len(recent_accesses))]
                    avg_interval = sum(intervals) / len(intervals)
                    
                    # Predict next access
                    next_access = recent_accesses[-1] + avg_interval
                    if 0 < next_access - current_time < 300:  # Within 5 minutes
                        # Promote likely-to-be-accessed items
                        if key not in self.hot_cache and key in self.warm_cache:
                            self.hot_cache[key] = self.warm_cache[key]
                            del self.warm_cache[key]
    
    def clear(self):
        """Clear all cache levels"""
        self.hot_cache.clear()
        self.warm_cache.clear()
        self.cold_cache.clear()
        self.access_pattern.clear()
        self.cache_stats.clear()
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        total_requests = sum(self.cache_stats.values())
        hit_rate = 0.0
        if total_requests > 0:
            hits = (self.cache_stats['hot_hits'] + 
                   self.cache_stats['warm_hits'] + 
                   self.cache_stats['cold_hits'])
            hit_rate = hits / total_requests
        
        return {
            'hit_rate': hit_rate,
            'total_requests': total_requests,
            'hot_cache_size': len(self.hot_cache),
            'warm_cache_size': len(self.warm_cache),
            'cold_cache_size': len(self.cold_cache),
            'stats': dict(self.cache_stats)
        }
    
    def shutdown(self):
        """Shutdown cache manager"""
        self._running = False
        if self._cache_manager_thread:
            self._cache_manager_thread.join(timeout=1.0)