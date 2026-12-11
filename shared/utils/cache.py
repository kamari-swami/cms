import aiomcache
from typing import Optional

_cache: Optional[aiomcache.Client] = None

def set_cache(client: aiomcache.Client) -> None:
    """Register the global Memcached client.

    Called once during Litestar lifespan startup after ``aiomcache.Client``
    is initialized.

    @param client: Ready-to-use ``aiomcache.Client`` instance.
    @return: None
    """
    global _cache # pylint: disable=global-statement
    _cache = client


def get_cache() -> Optional[aiomcache.Client]:
    """Return the global Memcached client, or ``None`` if not initialized.

    @return: ``aiomcache.Client`` or ``None``.
    """
    return _cache