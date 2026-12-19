import inspect
from functools import partial
from collections.abc import Callable
from typing import Any
from domain.models import GameState
from presentation.commands import requires_role
from aplication.services import *
from aplication.quests import *
from aplication.expeditions import *
from domain.admin import *
from presentation.reports import *

class Game:
    def __init__(self, state: GameState) -> None:
        self.state = state
        self.commands: dict[str, Callable[..., bool]] = {
            "craft": partial(craft, state),
            "equip": partial(equip, state),
            "learn": partial(learn, state),
            "save_build": partial(save_build, state),
            "accept": partial(accept, state),
            "claim": partial(claim, state),
            "party": partial(create_party, state),
            "march": partial(march, state),
            "rename_player": partial(
                requires_role("admin")(rename_player), state
            ),
            "rename_quest": partial(
                requires_role("admin")(rename_quest), state
            ),
            "set_role": partial(
                requires_role("admin")(set_role), state
            ),
        }

    def execute(self, actor: str, command: str, **args: Any) -> bool:
        ok = False
        try:
            player = self.state.players.get(actor)
            handler = self.commands.get(command)
            print("ACTOR:", actor)
            print("COMMAND:", command)
            print("ARGS:", args)
            print("HANDLER:", handler)
            if player is not None and handler is not None:
                if player.role in ("player", "admin"):
                    inspect.signature(handler).bind(actor, **args)
                    ok = bool(handler(actor, **args))

        except (TypeError, KeyError, ValueError):
            ok = False

        self.state.log.append({
            "actor": actor,
            "command": command,
            "ok": ok,
        })

        return ok


    def report(self, party: str) -> bytes | None:
        return report(self.state, party)
