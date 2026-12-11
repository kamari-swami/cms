from typing import Any

_app_state: Any = None

# ---------------------------------------------------------------------------
# App state accessor
# ---------------------------------------------------------------------------


def set_app_state(state: Any) -> None:
    """Store the Litestar app state for access outside request context.

    @param state: The ``app.state`` object from the Litestar application.
    """
    global _app_state  # pylint: disable=global-statement
    _app_state = state


def get_app_state() -> Any:
    """Return the stored Litestar app state, or None if not yet set."""
    return _app_state