from urllib.parse import urlsplit, urlunsplit


def normalize_url(url: str) -> str:
    """Canonicalize a URL for comparison and batch deduplication."""
    parsed = urlsplit(url.strip())
    scheme = parsed.scheme.casefold()
    hostname = (parsed.hostname or "").casefold().removeprefix("www.")
    if not scheme or not hostname:
        return url.strip()

    port = parsed.port
    default_port = (scheme == "http" and port == 80) or (
        scheme == "https" and port == 443
    )
    authority = hostname if not port or default_port else f"{hostname}:{port}"
    path = parsed.path.rstrip("/") or "/"
    query = "&".join(
        part
        for part in parsed.query.split("&")
        if part
        and part.split("=", 1)[0].casefold() not in {"ref", "aff"}
        and not part.split("=", 1)[0].casefold().startswith("utm_")
    )

    return urlunsplit((scheme, authority, path, query, ""))
