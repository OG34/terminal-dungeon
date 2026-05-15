#!/usr/bin/env python3
"""Terminal Dungeon — a roguelike powered by Claude AI."""
import sys
import os

# Load .env before anything else
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

import readchar

from dungeon import Dungeon
from player import Player
from claude_ai import ClaudeAI
from ui import UI, Colors as C
from scores import save_score, show_scores


class Game:
    def __init__(self):
        self.ui = UI()
        self.player = Player()
        self.ai = ClaudeAI()
        self.dungeon = Dungeon()
        self.messages = []
        self.room_desc = ""
        self.running = True

    def add_msg(self, text: str):
        self.messages.append(text)

    def run(self):
        self.ui.show_title()
        self.ui.show_loading()
        intro = self.ai.generate_intro()
        self.add_msg(f"{C.CYAN}{intro}{C.RESET}")
        self._enter_current_room()

        while self.running and self.player.is_alive:
            self.ui.render(self.dungeon, self.player, self.messages, self.room_desc)
            self._handle_input()

        if not self.player.is_alive:
            self._end_game(cause="You have been slain by the dungeon's darkness.")

    def _enter_current_room(self):
        room = self.dungeon.current_room()
        self.player.rooms_visited += 1
        exits = list(room.exits.keys())
        self.room_desc = self.ai.describe_room(
            room.room_type, exits, len(room.items), len([e for e in room.enemies if e.is_alive])
        )
        if room.room_type == "exit":
            self.add_msg(f"{C.BMAGENTA}You found the exit! The dungeon goes deeper...{C.RESET}")

    def _handle_input(self):
        key = readchar.readkey().lower()

        if key in ("w", "a", "s", "d"):
            direction = {"w": "n", "a": "w", "s": "s", "d": "e"}[key]
            self._move(direction)
        elif key == "f":
            self._fight()
        elif key == "l":
            self._loot()
        elif key == "i":
            self._inspect()
        elif key == "p":
            self._use_potion()
        elif key == "q":
            self._quit()

    def _move(self, direction: str):
        room = self.dungeon.current_room()
        alive_enemies = [e for e in room.enemies if e.is_alive]
        if alive_enemies:
            self.add_msg(f"{C.BRED}You can't flee — enemies block your path!{C.RESET}")
            return

        if direction not in room.exits:
            self.add_msg(f"{C.DIM}No passage to the {direction}.{C.RESET}")
            return

        next_room = self.dungeon.move(direction)
        if next_room:
            self.add_msg(f"{C.DIM}You move {direction}.{C.RESET}")
            self._enter_current_room()

    def _fight(self):
        room = self.dungeon.current_room()
        alive = [e for e in room.enemies if e.is_alive]
        if not alive:
            self.add_msg(f"{C.DIM}No enemies here to fight.{C.RESET}")
            return

        enemy = alive[0]
        dmg_dealt = max(1, self.player.attack - enemy.defense)
        enemy.hp -= dmg_dealt

        if not enemy.is_alive:
            gold = enemy.loot_gold()
            self.player.gold += gold
            self.player.enemies_killed += 1
            self.add_msg(
                f"{C.BGREEN}You slay the {enemy.name}! "
                f"+{gold}g{C.RESET}"
            )
            if enemy.drop:
                room.items.append(enemy.drop)
                self.add_msg(f"{C.BYELLOW}  ▸ {enemy.name} dropped {enemy.drop['name']}!{C.RESET}")
        else:
            # Enemy counter-attacks
            dmg_taken = self.player.take_damage(enemy.attack)
            self.add_msg(
                f"{C.BYELLOW}You hit {enemy.name} for {dmg_dealt} dmg. "
                f"{C.BRED}{enemy.name} hits back for {dmg_taken} dmg.{C.RESET}"
            )

    def _loot(self):
        room = self.dungeon.current_room()
        alive = [e for e in room.enemies if e.is_alive]
        if alive:
            self.add_msg(f"{C.BRED}Defeat the enemies first!{C.RESET}")
            return
        if not room.items:
            self.add_msg(f"{C.DIM}Nothing left to loot here.{C.RESET}")
            return

        item = room.items.pop(0)
        if self.player.add_item(item):
            bonus = item.get("bonus", 0)
            bonus_str = f" (+{bonus})" if bonus else ""
            self.add_msg(f"{C.BYELLOW}You pick up {item['name']}{bonus_str}.{C.RESET}")
        else:
            room.items.insert(0, item)
            self.add_msg(f"{C.BRED}Inventory full! Drop something first.{C.RESET}")

    def _inspect(self):
        room = self.dungeon.current_room()
        desc = self.ai.inspect_room(room.room_type, [e for e in room.enemies if e.is_alive])
        self.add_msg(f"{C.CYAN}{desc}{C.RESET}")

    def _use_potion(self):
        healed = self.player.use_potion()
        if healed:
            self.add_msg(f"{C.BGREEN}You drink a potion and recover {healed} HP.{C.RESET}")
        else:
            self.add_msg(f"{C.DIM}No potions in your inventory.{C.RESET}")

    def _quit(self):
        self.ui.clear()
        print(f"\n  {C.BYELLOW}Retreating from the dungeon...{C.RESET}\n")
        self._end_game(cause="You fled the dungeon.")

    def _end_game(self, cause=""):
        self.running = False
        self.ui.show_death(self.player, cause)

        name = input(f"  Enter your name for the scoreboard (max 15 chars): ").strip()[:15] or "Unknown"
        save_score(name, self.player.score, self.player.floor, self.player.gold)

        print(f"\n  {C.BOLD}HIGH SCORES{C.RESET}")
        self.ui.print_divider()
        show_scores()
        self.ui.print_divider()
        print()
        sys.exit(0)


if __name__ == "__main__":
    try:
        Game().run()
    except KeyboardInterrupt:
        print("\n\n  Goodbye, adventurer.\n")
        sys.exit(0)
