import random
from dataclasses import dataclass, field
from typing import Dict, List, Optional
from enemy import Enemy, ITEM_DROPS

GRID_W = 5
GRID_H = 5

DIRECTIONS = {"n": (0, -1), "s": (0, 1), "w": (-1, 0), "e": (1, 0)}
OPPOSITE = {"n": "s", "s": "n", "w": "e", "e": "w"}


@dataclass
class Room:
    room_id: int
    x: int
    y: int
    room_type: str = "normal"
    exits: Dict[str, int] = field(default_factory=dict)
    enemies: List[Enemy] = field(default_factory=list)
    items: List[dict] = field(default_factory=list)
    visited: bool = False
    looted: bool = False


class Dungeon:
    def __init__(self):
        self.rooms: Dict[int, Room] = {}
        self.grid: Dict[tuple, int] = {}
        self._generate()
        self.position = (0, 0)
        self.current_room_id = self.grid[(0, 0)]
        self.rooms[self.current_room_id].visited = True

    def _generate(self):
        # Create all rooms
        rid = 0
        for y in range(GRID_H):
            for x in range(GRID_W):
                room_type = self._assign_type(x, y)
                room = Room(room_id=rid, x=x, y=y, room_type=room_type)
                self.rooms[rid] = room
                self.grid[(x, y)] = rid
                rid += 1

        # Connect rooms with exits (ensure full connectivity first)
        self._connect_rooms()

        # Populate enemies and items
        for room in self.rooms.values():
            self._populate_room(room)

    def _assign_type(self, x, y):
        if x == 0 and y == 0:
            return "entrance"
        if x == GRID_W - 1 and y == GRID_H - 1:
            return "exit"
        difficulty = x + y
        roll = random.random()
        if difficulty >= 5 and roll < 0.20:
            return "monster"
        if roll < 0.15:
            return "treasure"
        if roll < 0.30:
            return "monster"
        return "normal"

    def _connect_rooms(self):
        # Build spanning tree first to guarantee connectivity
        visited = {(0, 0)}
        frontier = [(0, 0)]
        edges = []

        all_cells = [(x, y) for y in range(GRID_H) for x in range(GRID_W)]

        while len(visited) < len(all_cells):
            random.shuffle(frontier)
            for pos in frontier:
                x, y = pos
                dirs = list(DIRECTIONS.items())
                random.shuffle(dirs)
                for d, (dx, dy) in dirs:
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < GRID_W and 0 <= ny < GRID_H and (nx, ny) not in visited:
                        edges.append((pos, (nx, ny), d))
                        visited.add((nx, ny))
                        frontier.append((nx, ny))
                        break

        # Apply spanning tree edges
        for (x1, y1), (x2, y2), d in edges:
            r1 = self.rooms[self.grid[(x1, y1)]]
            r2 = self.rooms[self.grid[(x2, y2)]]
            r1.exits[d] = r2.room_id
            r2.exits[OPPOSITE[d]] = r1.room_id

        # Add extra random connections at ~50% probability
        for y in range(GRID_H):
            for x in range(GRID_W):
                for d, (dx, dy) in DIRECTIONS.items():
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < GRID_W and 0 <= ny < GRID_H:
                        r1 = self.rooms[self.grid[(x, y)]]
                        r2 = self.rooms[self.grid[(nx, ny)]]
                        if d not in r1.exits and random.random() < 0.50:
                            r1.exits[d] = r2.room_id
                            r2.exits[OPPOSITE[d]] = r1.room_id

    def _populate_room(self, room: Room):
        if room.room_type == "entrance":
            return

        difficulty = room.x + room.y

        if room.room_type in ("normal", "monster"):
            num_enemies = random.randint(1, 2) if room.room_type == "monster" else random.randint(0, 1)
            if difficulty >= 4:
                num_enemies = min(num_enemies + 1, 3)
            for _ in range(num_enemies):
                room.enemies.append(Enemy.random(difficulty))

        if room.room_type == "treasure":
            count = random.randint(2, 3)
            for _ in range(count):
                room.items.append(dict(random.choice(ITEM_DROPS)))
        elif room.room_type == "normal":
            if random.random() < 0.40:
                room.items.append(dict(random.choice(ITEM_DROPS)))

    def current_room(self) -> Room:
        return self.rooms[self.current_room_id]

    def move(self, direction: str) -> Optional[Room]:
        room = self.current_room()
        if direction not in room.exits:
            return None
        next_id = room.exits[direction]
        next_room = self.rooms[next_id]
        self.current_room_id = next_id
        self.position = (next_room.x, next_room.y)
        if not next_room.visited:
            next_room.visited = True
        return next_room
