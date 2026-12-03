"""Форум билдов, прошлый патч. Сделано на коленке, работает, скандалит.

Файл нужен только затем, чтобы воспроизвести обе жалобы из тикета.
Чинить его не надо: новую версию ты пишешь в builds.py.
"""

from world import BALANCE, Enchantment, Guild, Item, Player, character_stats
import weakref

class Build:
    def __init__(self, name, items, author):
        self.name = name
        self.items = list(items) if items else []
        self.stats = character_stats(items)
        self.author_link = weakref.ref(author)
        self.author_name = author.name
        if author.guild is not None:
            self.guild_tag = author.guild.tag
        else:
            self.guild_tag = None
        self.parent = None
    @property
    def author(self):
        return self.author_link()


class Forum:
    def __init__(self):
        self.builds = []
        self._likes = {}
    def post(self, build):
        """Выложить билд на форум."""
        self.builds.append(build)
        self._likes[build] = 0

    def like(self, build):
        """Поставить билду лайк."""
        self._likes[build] +=1

    def likes(self, build):
        """Сколько у билда лайков."""
        return self._likes[build]
    
    def top(self, n=10):
        """n билдов с наибольшим числом лайков, по убыванию."""
        top_builds = sorted(self.builds, key = self._likes.get, reverse = True)
        return top_builds[:n]

FORUM = []


def publish(player, name):
    build_items = []
    for item in player.equipment:
        build_item_enchantments = []
        for enchantment in item.enchantments:
            new_enchantment = Enchantment(enchantment.name, enchantment.stat, enchantment.bonus)
            build_item_enchantments.append(new_enchantment)
        new_item = Item(item.name, item.kind, build_item_enchantments)
        build_items.append(new_item)
    build = Build(name, build_items, player)
    FORUM.append(build)
    return build

def fork(build, player, name):
    """Новый билд игрока player «на основе билда build»."""
    new_items = []
    for item in build.items:
        build_item_enchantments = []
        for enchantment in item.enchantments:
            new_enchantment = Enchantment(enchantment.name, enchantment.stat, enchantment.bonus)
            build_item_enchantments.append(new_enchantment)
        new_item = Item(item.name, item.kind, build_item_enchantments)
        new_items.append(new_item)
    new_build = Build(name, new_items, player)
    new_build.parent = build
    return new_build



def ancestry(build):
    """Цепочка от самого билда до корня: [build, родитель, дед, ...]."""
    tree = []
    now = build
    bilo = []
    while now is not None:
        if now in bilo:
            break
        bilo.append(now)
        tree.append(now)
        now = now.parent
    return tree
