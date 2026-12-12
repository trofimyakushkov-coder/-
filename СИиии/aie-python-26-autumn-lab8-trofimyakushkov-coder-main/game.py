import inspect
from functools import partial
from collections.abc import Callable
from typing import Any
from models import GameState
from commands import requires_role
import crafting
import quests
import expeditions
import admin
import reports

class Game:
    def __init__(self, state: GameState) -> None:
        self.state = state
        self.commands: dict[str, Callable[..., bool]] = {
            "craft": partial(crafting.craft, state),
            "equip": partial(crafting.equip, state),
            "learn": partial(crafting.learn, state),
            "save_build": partial(crafting.save_build, state),
            "accept": partial(quests.accept, state),
            "claim": partial(quests.claim, state),
            "party": partial(expeditions.create_party, state),
            "march": partial(expeditions.march, state),
            "rename_player": partial(
                requires_role("admin")(admin.rename_player), state
            ),
            "rename_quest": partial(
                requires_role("admin")(admin.rename_quest), state
            ),
            "set_role": partial(
                requires_role("admin")(admin.set_role), state
            ),
        }

    def execute(self, actor: str, command: str, **args: Any) -> bool:
        ok = False
        try:
            player = self.state.players.get(actor)
            handler = self.commands.get(command)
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
        return reports.report(self.state, party)