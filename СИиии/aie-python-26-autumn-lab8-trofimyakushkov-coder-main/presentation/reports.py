from domain.models import GameState

def report(state: GameState, party: str) -> bytes | None:
    saved_report = state.reports.get(party)
    if saved_report is None:
        return None
    lines = [
        f"Отряд: {saved_report['party']}",
        f"Этапов пройдено: {saved_report['steps']}",
    ]
    for member in saved_report["members"].values():
        lines.append(
            f"{member['name']}: энергия {member['energy']}"
        )
    return "\n".join(lines).encode("utf-8")