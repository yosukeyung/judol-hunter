def build_illegal_urls_redis_key(prefix: str) -> str:
    """Build the Redis list key for queued illegal URLs.

    Args:
        prefix: Key prefix configured for Redis.

    Returns:
        Full Redis key name.
    """
    return f"{prefix}:illegal_urls"
