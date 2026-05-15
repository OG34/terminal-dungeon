class Player:
    def __init__(self):
        self.hp = 100
        self.max_hp = 100
        self.gold = 0
        self.attack = 12
        self.defense = 5
        self.inventory = []
        self.floor = 1
        self.rooms_visited = 0
        self.enemies_killed = 0

    @property
    def is_alive(self):
        return self.hp > 0

    @property
    def score(self):
        return self.gold * 2 + self.rooms_visited * 10 + self.enemies_killed * 25 + self.floor * 100

    def use_potion(self):
        for i, item in enumerate(self.inventory):
            if item.get("type") == "potion":
                healed = min(35, self.max_hp - self.hp)
                self.hp += healed
                self.inventory.pop(i)
                return healed
        return 0

    def add_item(self, item):
        if len(self.inventory) >= 10:
            return False
        self.inventory.append(item)
        if item.get("type") == "weapon":
            self.attack += item.get("bonus", 0)
        elif item.get("type") == "armor":
            self.defense += item.get("bonus", 0)
        return True

    def take_damage(self, amount):
        dmg = max(1, amount - self.defense)
        self.hp -= dmg
        return dmg
