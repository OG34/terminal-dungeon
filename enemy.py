import random
from dataclasses import dataclass, field
from typing import Optional

ENEMY_TEMPLATES = [
    {"name": "Goblin",         "hp": 25,  "attack": 8,  "defense": 2, "gold": (3, 8),   "xp": 10},
    {"name": "Skeleton",       "hp": 30,  "attack": 10, "defense": 3, "gold": (2, 6),   "xp": 12},
    {"name": "Orc Warrior",    "hp": 50,  "attack": 14, "defense": 6, "gold": (8, 15),  "xp": 25},
    {"name": "Dark Mage",      "hp": 35,  "attack": 18, "defense": 2, "gold": (10, 20), "xp": 30},
    {"name": "Cave Troll",     "hp": 70,  "attack": 16, "defense": 8, "gold": (5, 12),  "xp": 35},
    {"name": "Shadow Wraith",  "hp": 45,  "attack": 20, "defense": 4, "gold": (15, 25), "xp": 40},
    {"name": "Dragon Hatchling","hp": 90, "attack": 22, "defense": 10,"gold": (20, 40), "xp": 60},
]

ITEM_DROPS = [
    {"name": "Health Potion",  "type": "potion",  "bonus": 0},
    {"name": "Rusty Sword",    "type": "weapon",  "bonus": 3},
    {"name": "Leather Vest",   "type": "armor",   "bonus": 2},
    {"name": "Enchanted Blade","type": "weapon",  "bonus": 6},
    {"name": "Chain Mail",     "type": "armor",   "bonus": 4},
]


@dataclass
class Enemy:
    name: str
    hp: int
    max_hp: int
    attack: int
    defense: int
    gold_range: tuple
    drop: Optional[dict] = None

    @classmethod
    def random(cls, difficulty: int = 0):
        template = random.choice(ENEMY_TEMPLATES)
        scale = 1 + difficulty * 0.15
        hp = int(template["hp"] * scale)
        atk = int(template["attack"] * scale)
        dfn = int(template["defense"] * scale)
        drop = None
        if random.random() < 0.30:
            drop = dict(random.choice(ITEM_DROPS))
        return cls(
            name=template["name"],
            hp=hp,
            max_hp=hp,
            attack=atk,
            defense=dfn,
            gold_range=template["gold"],
            drop=drop,
        )

    @property
    def is_alive(self):
        return self.hp > 0

    def take_damage(self, amount):
        dmg = max(1, amount - self.defense)
        self.hp -= dmg
        return dmg

    def loot_gold(self):
        return random.randint(*self.gold_range)
