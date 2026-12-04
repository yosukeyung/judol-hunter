def build_illegal_urls_redis_key(prefix: str) -> str:
    """Build the Redis list key for queued illegal URLs.

    Args:
        prefix: Key prefix configured for Redis; may be empty.

    Returns:
        Full Redis key name, ``"<prefix>:illegal_urls"`` or ``"illegal_urls"``
        when no prefix is configured.
    """
    if not prefix:
        return "illegal_urls"

    return f"{prefix}:illegal_urls"
