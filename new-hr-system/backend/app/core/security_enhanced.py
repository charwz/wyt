"""
Enhanced security utilities with advanced protection mechanisms.
"""
import hashlib
import hmac
import json
import secrets
import string
import time
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple, Union
from urllib.parse import quote, unquote

import bcrypt
from jose import JWTError, jwt
from passlib.context import CryptContext

from app.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)

# Enhanced password hashing with Argon2 (if available) or bcrypt
pwd_context = CryptContext(
    schemes=["bcrypt", "argon2"],
    deprecated="auto",
    bcrypt__rounds=12,
)


class SecurityError(Exception):
    """Base security exception."""
    pass


class AuthenticationError(SecurityError):
    """Authentication failure."""
    pass


class AuthorizationError(SecurityError):
    """Authorization failure."""
    pass


class RateLimitError(SecurityError):
    """Rate limit exceeded."""
    pass


class InputValidationError(SecurityError):
    """Input validation failure."""
    pass


# ============== Password Security ==============

def generate_secure_password(length: int = 16) -> str:
    """Generate a cryptographically secure password."""
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*"

    # Ensure at least one of each type
    password = [
        secrets.choice(string.ascii_lowercase),
        secrets.choice(string.ascii_uppercase),
        secrets.choice(string.digits),
        secrets.choice("!@#$%^&*"),
    ]

    # Fill remaining with random choices
    password += [secrets.choice(alphabet) for _ in range(length - 4)]

    # Shuffle to avoid predictable positions
    secrets.SystemRandom().shuffle(password)

    return ''.join(password)


def hash_password(password: str) -> str:
    """Hash a password with bcrypt."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash."""
    try:
        return pwd_context.verify(plain_password, hashed_password)
    except Exception as e:
        logger.error(f"Password verification error: {e}")
        return False


def needs_password_rehash(hashed_password: str) -> bool:
    """Check if password needs to be rehashed."""
    return pwd_context.needs_update(hashed_password)


# ============== JWT Token Security ==============

def create_access_token(
    subject: Union[str, int],
    expires_delta: Optional[timedelta] = None,
    additional_claims: Optional[Dict[str, Any]] = None,
    jti: Optional[str] = None,
) -> str:
    """Create a secure JWT access token."""
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            minutes=settings.access_token_expire_minutes
        )

    to_encode = {
        "exp": expire,
        "sub": str(subject),
        "iat": datetime.utcnow(),
        "type": "access",
        "jti": jti or secrets.token_urlsafe(16),
    }

    if additional_claims:
        # Prevent overwriting critical claims
        for key in ["exp", "sub", "iat", "type", "jti"]:
            additional_claims.pop(key, None)
        to_encode.update(additional_claims)

    encoded_jwt = jwt.encode(
        to_encode,
        settings.secret_key,
        algorithm=settings.algorithm,
    )
    return encoded_jwt


def create_refresh_token(
    subject: Union[str, int],
    expires_delta: Optional[timedelta] = None,
    jti: Optional[str] = None,
) -> str:
    """Create a secure JWT refresh token."""
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            days=settings.refresh_token_expire_days
        )

    to_encode = {
        "exp": expire,
        "sub": str(subject),
        "iat": datetime.utcnow(),
        "type": "refresh",
        "jti": jti or secrets.token_urlsafe(16),
    }

    encoded_jwt = jwt.encode(
        to_encode,
        settings.secret_key,
        algorithm=settings.algorithm,
    )
    return encoded_jwt


def decode_token(token: str, verify_exp: bool = True) -> Dict[str, Any]:
    """Decode and verify a JWT token."""
    try:
        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=[settings.algorithm],
            options={"verify_exp": verify_exp},
        )
        return payload
    except JWTError as e:
        raise AuthenticationError(f"Invalid token: {str(e)}")


def verify_token_type(token: str, expected_type: str) -> Dict[str, Any]:
    """Verify token and check its type."""
    payload = decode_token(token)

    token_type = payload.get("type")
    if token_type != expected_type:
        raise AuthenticationError(
            f"Invalid token type. Expected {expected_type}, got {token_type}"
        )

    return payload


# ============== Rate Limiting ==============

class RateLimiter:
    """Token bucket rate limiter with Redis backend."""

    def __init__(self, redis_client=None):
        self._redis = redis_client
        self._local_buckets: Dict[str, Dict] = {}
        self._lock = asyncio.Lock()

    async def is_allowed(
        self,
        key: str,
        max_requests: int = 100,
        window_seconds: int = 60,
    ) -> Tuple[bool, Dict]:
        """
        Check if request is allowed under rate limit.

        Returns:
            Tuple of (is_allowed, metadata)
        """
        now = time.time()

        # Try Redis first if available
        if self._redis:
            try:
                return await self._check_redis(key, max_requests, window_seconds, now)
            except Exception as e:
                logger.warning(f"Redis rate limit check failed: {e}")

        # Fall back to local in-memory rate limiting
        return await self._check_local(key, max_requests, window_seconds, now)

    async def _check_redis(
        self,
        key: str,
        max_requests: int,
        window_seconds: int,
        now: float,
    ) -> Tuple[bool, Dict]:
        """Check rate limit using Redis."""
        redis_key = f"rate_limit:{key}"

        # Use Redis Lua script for atomic operations
        lua_script = """
        local key = KEYS[1]
        local now = tonumber(ARGV[1])
        local window = tonumber(ARGV[2])
        local max = tonumber(ARGV[3])

        -- Remove expired entries
        redis.call('ZREMRANGEBYSCORE', key, 0, now - window)

        -- Count current entries
        local count = redis.call('ZCARD', key)

        -- Check if allowed
        local allowed = count < max

        if allowed then
            -- Add current request
            redis.call('ZADD', key, now, now)
            -- Set expiry on the key
            redis.call('EXPIRE', key, window)
        end

        -- Get remaining count
        local remaining = max - redis.call('ZCARD', key)

        return {allowed and 1 or 0, remaining, max - count - 1}
        """

        try:
            result = await self._redis.eval(
                lua_script,
                1,
                redis_key,
                now,
                window_seconds,
                max_requests
            )

            is_allowed = bool(result[0])
            remaining = result[1]

            return is_allowed, {
                "limit": max_requests,
                "remaining": max(0, remaining),
                "window": window_seconds,
                "reset_after": window_seconds,
            }
        except Exception as e:
            logger.error(f"Redis rate limit Lua script failed: {e}")
            raise

    async def _check_local(
        self,
        key: str,
        max_requests: int,
        window_seconds: int,
        now: float,
    ) -> Tuple[bool, Dict]:
        """Check rate limit using local in-memory storage."""
        async with self._lock:
            bucket = self._local_buckets.get(key)

            if bucket is None:
                bucket = {
                    "tokens": max_requests,
                    "last_update": now,
                }
                self._local_buckets[key] = bucket

            # Calculate tokens to add
            time_passed = now - bucket["last_update"]
            tokens_to_add = time_passed * (max_requests / window_seconds)

            bucket["tokens"] = min(max_requests, bucket["tokens"] + tokens_to_add)
            bucket["last_update"] = now

            # Check if allowed
            if bucket["tokens"] >= 1:
                bucket["tokens"] -= 1
                is_allowed = True
            else:
                is_allowed = False

            # Clean up old buckets periodically
            if len(self._local_buckets) > 10000:
                cutoff = now - window_seconds * 2
                self._local_buckets = {
                    k: v for k, v in self._local_buckets.items()
                    if v["last_update"] > cutoff
                }

            return is_allowed, {
                "limit": max_requests,
                "remaining": int(bucket["tokens"]),
                "window": window_seconds,
                "reset_after": int((1 - bucket["tokens"]) / (max_requests / window_seconds)) if not is_allowed else 0,
            }


# Global rate limiter instance
rate_limiter = RateLimiter()


# Rate limiting decorator
def rate_limit(
    key_func: Callable = None,
    max_requests: int = 100,
    window_seconds: int = 60,
    key_prefix: str = ""
):
    """Decorator to apply rate limiting to endpoints."""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            # Generate rate limit key
            if key_func:
                key = f"{key_prefix}:{key_func(*args, **kwargs)}"
            else:
                # Default: use function name
                key = f"{key_prefix}:{func.__name__}"

            # Check rate limit
            is_allowed, metadata = await rate_limiter.is_allowed(
                key, max_requests, window_seconds
            )

            if not is_allowed:
                from fastapi import HTTPException
                raise HTTPException(
                    status_code=429,
                    detail={
                        "message": "Rate limit exceeded",
                        "retry_after": metadata["reset_after"],
                    },
                )

            return await func(*args, **kwargs)

        return async_wrapper
    return decorator
