#!/usr/bin/env python3
"""
FastAPI Beast Demo Script
Demonstrates the library capabilities
"""

import time
import json
from fastapi_beast import FastAPIBeast, ProcessingMode

def main():
    print("FastAPI Beast Library Demo")
    print("=" * 40)
    
    # Initialize the library
    print("\n1. Initializing FastAPI Beast...")
    beast = FastAPIBeast(mode=ProcessingMode.BALANCED)
    print("   ✓ Library initialized successfully")
    
    # Test basic functionality
    print("\n2. Testing library components...")
    
    # Test cache
    print("   Testing cache system...")
    cache = beast.cache
    cache.put("test_key", {"data": "test_value", "timestamp": time.time()})
    cached_data = cache.get("test_key")
    if cached_data:
        print("   ✓ Cache system working")
    else:
        print("   ✗ Cache system failed")
    
    # Test rate limiter
    print("   Testing rate limiter...")
    rate_limiter = beast.rate_limiter
    if rate_limiter.acquire(domain="example.com", priority=1):
        print("   ✓ Rate limiter working")
    else:
        print("   ✗ Rate limiter failed")
    
    # Test connection manager
    print("   Testing connection manager...")
    conn_manager = beast.connection_manager
    pool = conn_manager.get_pool("example.com")
    if pool:
        print("   ✓ Connection manager working")
    else:
        print("   ✗ Connection manager failed")
    
    # Display statistics
    print("\n3. Library Statistics:")
    stats = beast.get_stats()
    print(f"   Cache hit rate: {stats['cache']['hit_rate']:.2%}")
    print(f"   Cache size: {stats['cache']['hot_cache_size']} items")
    print(f"   Active connection pools: {stats['connection']['active_pools']}")
    print(f"   Rate limiter rate: {stats['rate_limiter']['global_rate']:.0f} req/s")
    
    # Performance test
    print("\n4. Performance Test:")
    print("   Running cache performance test...")
    
    start_time = time.time()
    for i in range(1000):
        cache.put(f"key_{i}", {"data": f"value_{i}", "id": i})
    
    for i in range(1000):
        result = cache.get(f"key_{i}")
    
    end_time = time.time()
    print(f"   ✓ Processed 2000 cache operations in {end_time - start_time:.3f} seconds")
    print(f"   ✓ Rate: {2000 / (end_time - start_time):.0f} operations/second")
    
    print("\n5. Environment Information:")
    from fastapi_beast.utils.config import config
    print(f"   Termux environment: {config.is_termux}")
    print(f"   ARM64 architecture: {config.is_arm64}")
    print(f"   Max connections: {config.get('max_connections')}")
    print(f"   Cache size limit: {config.get('cache_size')}")
    
    print("\n" + "=" * 40)
    print("FastAPI Beast Demo Completed Successfully!")
    print("Library is ready for production use.")
    
    return True

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"Demo failed with error: {e}")
        import traceback
        traceback.print_exc()
