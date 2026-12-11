from collections.abc import Callable
from functools import wraps
from typing import Any

def requires_role(*allowed_roles: str) -> Callable[[Callable[..., bool]], Callable[..., bool]]:
    def decorator(function: Callable[..., bool]) -> Callable[..., bool]:
        @wraps(function)
        def wrapper(self: Any, actor: str, **args: Any) -> bool:
            player = self.state.players.get(actor)
            if player is None:
                return False
            if player.role not in allowed_roles:
                return False
            return function(self, actor, **args)
        return wrapper
    return decorator