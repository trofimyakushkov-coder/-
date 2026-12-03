from typing import Any

class Adventurer:
    def __init__(self, name: str, energy: int = 100) -> None:
        self.name: str = name
        self.energy: int = energy

    def spend(self, amount: int) -> bool:
        if self.energy < amount:
            return False
        self.energy -= amount
        return True

    def recover(self, amount: int) -> None:
        self.energy = min(100, self.energy + amount)

#Транзакцию действий, 3 функции, 1 - бегин(начало, пробегаемся по всему списку), 2 - коммит(поддтверждение), 3 - руллбек(откат)
#обьединить несколько действий в одно, во время транзакция можно посмотреть кол-во энергии

class Expedition:
    def __init__(self, members: list[Adventurer]) -> None:
        self.members: list[Adventurer] = []
        members_id: set[int] = set()
        for player in members:
            if id(player) not in members_id:
                self.members.append(player)
                members_id.add(id(player))
        self.state: str = "open"
        self.transaction: bool = False
        self.saved_energy: dict[Adventurer, int] = {}

    def begin(self) -> bool:
        if self.state == "closed" or self.transaction:
            return False
        self.saved_energy = {
            player: player.energy
            for player in self.members
        }
        self.transaction = True
        return True

    def commit(self) -> bool:
        if not self.transaction:
            return False
        self.saved_energy.clear()
        self.transaction = False
        return True
        
    def roolback(self) -> bool:
        if not self.transaction:
            return False
        for player, energy in self.saved_energy.items():
            player.energy = energy
        self.saved_energy.clear()
        self.transaction = False
        return True

    def march(self, cost: int) -> bool:
        if self.state == "closed" or len(self.members) == 0:
            return False
        for player in self.members:
            if player.energy < cost:
                return False
        for player in self.members:
            player.spend(cost)
        return True

    def close(self) -> bool:
        if self.state == "open":
            self.state = "closed"
            return True
        return False

    def report(self) -> list[tuple[str, int]]:
        report: list[tuple[str, int]] = []
        for player in self.members:
            report.append((player.name, player.energy))
        return report