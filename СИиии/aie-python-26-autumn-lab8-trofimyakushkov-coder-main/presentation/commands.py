from collections.abc import Callable
from functools import wraps
from typing import Any
from domain.models import GameState

def requires_role(
    *allowed_roles: str,
) -> Callable[[Callable[..., bool]], Callable[..., bool]]:
    def decorator(
        function: Callable[..., bool],
    ) -> Callable[..., bool]:
        @wraps(function)
        def wrapper(
            state: GameState,
            actor: str,
            **args: Any,
        ) -> bool:
            player = state.players.get(actor)
            if player is None or player.role not in allowed_roles:
                return False
            return function(state, actor, **args)
        return wrapper
    return decorator