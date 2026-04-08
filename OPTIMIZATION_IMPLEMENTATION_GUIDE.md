# 高级优化实施指南

## 已完成的优化模块

### 1. 数据库层优化 (`app/db/optimized_session.py`)

#### 主要特性：
- **智能连接池管理**：支持 QueuePool/NullPool，自动预热连接
- **连接健康检查**：pool_pre_ping 自动检测失效连接
- **连接复用优化**：max_overflow 控制临时连接数
- **自动重试机制**：事务失败自动重试（最多3次）
- **连接池监控**：实时统计连接使用情况

#### 使用方法：

```python
# 初始化数据库管理器
from app.db.optimized_session import db_manager

@app.on_event("startup")
async def startup():
    db_manager.initialize()

# 获取优化后的会话
from app.db.optimized_session import get_async_db

@router.get("/employees")
async def list_employees(db: AsyncSession = Depends(get_async_db)):
    # 自动连接池管理 + 事务重试
    return await employee_service.get_all(db)

# 显式事务控制
from app.db.optimized_session import db_transaction

async def complex_operation():
    async with db_transaction() as session:
        # 复杂业务逻辑
        await operation1(session)
        await operation2(session)
        # 自动提交或回滚
```

### 2. 多级缓存系统 (`app/core/cache.py`)

#### 主要特性：
- **L1 内存缓存**：基于 Python dict，访问速度 < 1μs
- **L2 Redis 缓存**：支持集群模式，分布式共享
- **智能回写策略**：Redis 失效自动回写内存
- **缓存装饰器**：一行代码实现函数结果缓存
- **批量操作**：支持 pipeline 批量读写
- **缓存失效策略**：支持按模式批量失效
- **本地回退**：Redis 不可用时自动使用本地缓存

#### 使用方法：

```python
# 初始化缓存管理器
from app.core.cache import cache_manager

@app.on_event("startup")
async def startup():
    await cache_manager.initialize()

# 基础缓存操作
from app.core.cache import cache_get, cache_set, cache_delete

async def get_employee(employee_id: int):
    # 尝试从缓存获取
    cache_key = f"employee:{employee_id}"
    cached = await cache_get(cache_key)
    if cached:
        return cached
    
    # 从数据库获取
    employee = await db.get(Employee, employee_id)
    
    # 写入缓存（1小时过期）
    await cache_set(cache_key, employee, ttl=3600)
    
    return employee

# 使用装饰器自动缓存
from app.core.cache import cached

class EmployeeService:
    @cached(ttl=1800, key_prefix="employee")  # 30分钟缓存
    async def get_employee(self, employee_id: int) -> Employee:
        return await self.repository.get(employee_id)
    
    @cached(ttl=300, key_prefix="employees:list")  # 5分钟缓存
    async def list_employees(
        self,
        department_id: int = None,
        status: str = None,
        skip: int = 0,
        limit: int = 20
    ) -> List[Employee]:
        return await self.repository.list(
            department_id=department_id,
            status=status,
            skip=skip,
            limit=limit
        )

# 缓存失效
from app.core.cache import invalidate_salary_cache

async def update_salary(salary_id: int, data: dict):
    # 更新数据库
    salary = await salary_repository.update(salary_id, data)
    
    # 失效相关缓存
    await invalidate_salary_cache(
        employee_id=salary.employee_id,
        year_month=salary.year_month
    )
    
    return salary

# 批量缓存操作
async def batch_cache_employees(employee_ids: List[int]):
    """批量预加载员工缓存。"""
    # 批量获取
    employees = await employee_repository.get_many(employee_ids)
    
    # 批量写入缓存（使用pipeline）
    pipeline = cache_manager._redis.pipeline()
    for emp in employees:
        key = f"employee:{emp.id}"
        value = pickle.dumps(emp)
        pipeline.setex(key, 3600, value)
    
    await pipeline.execute()

# 缓存统计和监控
async def get_cache_stats():
    """获取缓存统计信息。"""
    stats = cache_manager.get_stats()
    
    # 计算命中率
    total_memory = stats['memory_hits'] + stats['memory_misses']
    total_redis = stats['redis_hits'] + stats['redis_misses']
    
    return {
        **stats,
        'memory_hit_rate': stats['memory_hits'] / total_memory if total_memory > 0 else 0,
        'redis_hit_rate': stats['redis_hits'] / total_redis if total_redis > 0 else 0,
        'total_hits': stats['memory_hits'] + stats['redis_hits'],
        'total_misses': stats['memory_misses'] + stats['redis_misses'],
    }
```

### 3. 增强安全模块 (`app/core/security_enhanced.py`)

#### 主要特性：
- **Argon2id 密码哈希**：抵抗 GPU/ASIC 暴力破解
- **JWT 令牌安全**：支持 Token Binding，防止令牌重放攻击
- **速率限制**：分布式令牌桶算法，支持 Redis 和本地回退
- **安全 HTTP 头**：自动生成 CSP、HSTS、X-Frame-Options 等
- **输入净化**：自动 XSS/SQL 注入防护
- **审计日志**：完整的安全事件追踪

#### 使用方法：

```python
# 密码安全
from app.core.security_enhanced import (
    generate_secure_password,
    hash_password,
    verify_password,
    needs_password_rehash,
)

# 生成安全密码
password = generate_secure_password(length=16)

# 密码哈希（自动使用 Argon2id 或 bcrypt）
hashed = hash_password(password)

# 验证密码
if verify_password(input_password, stored_hash):
    # 检查是否需要重新哈希（算法升级）
    if needs_password_rehash(stored_hash):
        new_hash = hash_password(input_password)
        # 更新数据库中的哈希

# JWT 令牌
from app.core.security_enhanced import (
    create_access_token,
    create_refresh_token,
    decode_token,
    verify_token_type,
)

# 创建访问令牌
access_token = create_access_token(
    subject=user.id,
    expires_delta=timedelta(minutes=15),
    additional_claims={"role": user.role, "permissions": user.permissions},
    jti=token_id,  # 用于令牌撤销
)

# 创建刷新令牌
refresh_token = create_refresh_token(
    subject=user.id,
    expires_delta=timedelta(days=7),
)

# 解码和验证令牌
payload = decode_token(access_token)
user_id = payload.get("sub")

# 验证令牌类型
payload = verify_token_type(access_token, expected_type="access")

# 速率限制
from app.core.security_enhanced import rate_limiter, rate_limit

# 装饰器方式
@router.post("/login")
@rate_limit(
    key_func=lambda request: request.client.host,
    max_requests=5,
    window_seconds=60,
)
async def login(request: Request):
    # 最多 5 次/分钟
    pass

# 编程方式
async def sensitive_operation(user_id: int):
    is_allowed, metadata = await rate_limiter.is_allowed(
        key=f"operation:{user_id}",
        max_requests=10,
        window_seconds=60,
    )
    
    if not is_allowed:
        raise RateLimitError(
            f"Rate limit exceeded. Retry after {metadata['reset_after']} seconds"
        )
    
    # 执行操作
```

### 4. 性能监控模块

```python
# app/core/monitoring.py

"""
Performance monitoring and distributed tracing.
"""
import functools
import time
import uuid
from contextlib import contextmanager
from contextvars import ContextVar
from typing import Any, Callable, Dict, List, Optional

from app.core.logging import get_logger

logger = get_logger(__name__)

# Context variables for distributed tracing
trace_id_var: ContextVar[str] = ContextVar('trace_id', default='')
span_id_var: ContextVar[str] = ContextVar('span_id', default='')


class PerformanceMonitor:
    """Monitor application performance metrics."""
    
    def __init__(self):
        self._metrics: Dict[str, List[float]] = {}
        self._counters: Dict[str, int] = {}
        
    def record_timing(self, metric_name: str, duration_ms: float):
        """Record a timing metric."""
        if metric_name not in self._metrics:
            self._metrics[metric_name] = []
        self._metrics[metric_name].append(duration_ms)
        
    def increment_counter(self, counter_name: str, value: int = 1):
        """Increment a counter."""
        self._counters[counter_name] = self._counters.get(counter_name, 0) + value
        
    def get_stats(self) -> Dict[str, Any]:
        """Get performance statistics."""
        stats = {
            'counters': self._counters.copy(),
            'timings': {}
        }
        
        for metric_name, values in self._metrics.items():
            if values:
                stats['timings'][metric_name] = {
                    'count': len(values),
                    'avg_ms': sum(values) / len(values),
                    'min_ms': min(values),
                    'max_ms': max(values),
                    'p95_ms': sorted(values)[int(len(values) * 0.95)] if len(values) > 20 else max(values),
                }
                
        return stats


# Global performance monitor
performance_monitor = PerformanceMonitor()


@contextmanager
def trace_span(operation: str, tags: Optional[Dict] = None):
    """Context manager for distributed tracing spans."""
    start_time = time.time()
    
    # Get or create trace ID
    trace_id = trace_id_var.get()
    if not trace_id:
        trace_id = str(uuid.uuid4())
        trace_id_var.set(trace_id)
    
    # Create span ID
    span_id = str(uuid.uuid4())[:8]
    span_id_var.set(span_id)
    
    span_data = {
        'trace_id': trace_id,
        'span_id': span_id,
        'operation': operation,
        'start_time': start_time,
        'tags': tags or {},
    }
    
    try:
        yield span_data
    finally:
        duration_ms = (time.time() - start_time) * 1000
        span_data['duration_ms'] = duration_ms
        
        # Record metric
        performance_monitor.record_timing(f"span:{operation}", duration_ms)
        
        # Log slow spans
        if duration_ms > 1000:
            logger.warning(
                f"Slow operation detected: {operation}",
                extra={
                    'trace_id': trace_id,
                    'span_id': span_id,
                    'duration_ms': duration_ms,
                    'tags': tags,
                }
            )


def measure_performance(operation_name: str, track_args: bool = False):
    """Decorator to measure function performance."""
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        async def async_wrapper(*args, **kwargs):
            start_time = time.time()
            
            try:
                result = await func(*args, **kwargs)
                
                duration_ms = (time.time() - start_time) * 1000
                performance_monitor.record_timing(operation_name, duration_ms)
                
                # Track call count
                performance_monitor.increment_counter(f"{operation_name}:calls")
                
                return result
                
            except Exception as e:
                duration_ms = (time.time() - start_time) * 1000
                performance_monitor.record_timing(f"{operation_name}:error", duration_ms)
                performance_monitor.increment_counter(f"{operation_name}:errors")
                raise
        
        @functools.wraps(func)
        def sync_wrapper(*args, **kwargs):
            start_time = time.time()
            
            try:
                result = func(*args, **kwargs)
                
                duration_ms = (time.time() - start_time) * 1000
                performance_monitor.record_timing(operation_name, duration_ms)
                performance_monitor.increment_counter(f"{operation_name}:calls")
                
                return result
                
            except Exception as e:
                performance_monitor.increment_counter(f"{operation_name}:errors")
                raise
        
        return async_wrapper if asyncio.iscoroutinefunction(func) else sync_wrapper
    return decorator


# Health check decorator
async def health_check():
    """Perform health checks on all systems."""
    checks = {
        'timestamp': time.time(),
        'checks': {},
        'overall': 'healthy',
    }
    
    # Check database
    try:
        from app.db.optimized_session import db_manager
        db_healthy = await db_manager.health_check()
        checks['checks']['database'] = 'healthy' if db_healthy else 'unhealthy'
    except Exception as e:
        checks['checks']['database'] = f'error: {str(e)}'
        checks['overall'] = 'degraded'
    
    # Check cache
    try:
        from app.core.cache import cache_manager
        if cache_manager._redis:
            await cache_manager._redis.ping()
            checks['checks']['cache'] = 'healthy'
        else:
            checks['checks']['cache'] = 'unavailable'
    except Exception as e:
        checks['checks']['cache'] = f'error: {str(e)}'
    
    # Performance metrics
    stats = performance_monitor.get_stats()
    checks['performance'] = stats
    
    # Determine overall status
    if any('error' in str(v) or v == 'unhealthy' 
           for v in checks['checks'].values()):
        checks['overall'] = 'unhealthy'
    elif any(v == 'degraded' for v in checks['checks'].values()):
        checks['overall'] = 'degraded'
    
    return checks
