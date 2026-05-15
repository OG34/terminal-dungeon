import os
import re
import sys


class Colors:
    RESET   = "\033[0m"
    BOLD    = "\033[1m"
    DIM     = "\033[2m"
    RED     = "\033[31m"
    GREEN   = "\033[32m"
    YELLOW  = "\033[33m"
    BLUE    = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN    = "\033[36m"
    WHITE   = "\033[37m"
    BRED    = "\033[91m"
    BGREEN  = "\033[92m"
    BYELLOW = "\033[93m"
    BBLUE   = "\033[94m"
    BMAGENTA= "\033[95m"
    BCYAN   = "\033[96m"
    BWHITE  = "\033[97m"

C = Colors

ROOM_SYMBOLS = {
    "entrance": C.BGREEN  + "E" + C.RESET,
    "exit":     C.BMAGENTA+ "X" + C.RESET,
    "monster":  C.BRED    + "M" + C.RESET,
    "treasure": C.BYELLOW + "T" + C.RESET,
    "normal":   C.BCYAN   + "." + C.RESET,
}

DIR_NAMES = {"n": "North", "s": "South", "w": "West", "e": "East"}

_ANSI_RE = re.compile(r'\x1b\[[0-9;]*m')


def _strip_ansi(text: str) -> str:
    return _ANSI_RE.sub("", text)


def _visible_len(text: str) -> int:
    return len(_strip_ansi(text))


class UI:
    MSG_LIMIT = 6

    def clear(self):
        os.system("cls" if os.name == "nt" else "clear")

    def show_title(self):
        self.clear()
        title = rf"""
{C.BMAGENTA}{C.BOLD}
  ████████╗███████╗██████╗ ███╗   ███╗██╗███╗   ██╗ █████╗ ██╗
  ╚══██╔══╝██╔════╝██╔══██╗████╗ ████║██║████╗  ██║██╔══██╗██║
     ██║   █████╗  ██████╔╝██╔████╔██║██║██╔██╗ ██║███████║██║
     ██║   ██╔══╝  ██╔══██╗██║╚██╔╝██║██║██║╚██╗██║██╔══██║██║
     ██║   ███████╗██║  ██║██║ ╚═╝ ██║██║██║ ╚████║██║  ██║███████╗
     ╚═╝   ╚══════╝╚═╝  ╚═╝╚═╝     ╚═╝╚═╝╚═╝  ╚═══╝╚═╝  ╚═╝╚══════╝

{C.BYELLOW}  ██████╗ ██╗   ██╗███╗   ██╗ ██████╗ ███████╗ ██████╗ ███╗   ██╗
  ██╔══██╗██║   ██║████╗  ██║██╔════╝ ██╔════╝██╔═══██╗████╗  ██║
  ██║  ██║██║   ██║██╔██╗ ██║██║  ███╗█████╗  ██║   ██║██╔██╗ ██║
  ██║  ██║██║   ██║██║╚██╗██║██║   ██║██╔══╝  ██║   ██║██║╚██╗██║
  ██████╔╝╚██████╔╝██║ ╚████║╚██████╔╝███████╗╚██████╔╝██║ ╚████║
  ╚═════╝  ╚═════╝ ╚═╝  ╚═══╝ ╚═════╝ ╚══════╝ ╚═════╝ ╚═╝  ╚═══╝
{C.RESET}"""
        print(title)
        print(f"  {C.DIM}Powered by Claude AI  |  ASCII Roguelike  |  Permadeath{C.RESET}")
        print()

    def show_loading(self, msg="Generating dungeon with Claude AI..."):
        print(f"\n  {C.BCYAN}⟳  {msg}{C.RESET}")

    def print_divider(self, char="─", width=70):
        print(f"  {C.DIM}{char * width}{C.RESET}")

    def hp_bar(self, current, maximum, width=20):
        ratio = current / maximum if maximum else 0
        filled = int(ratio * width)
        bar = "█" * filled + "░" * (width - filled)
        if ratio > 0.6:
            color = C.BGREEN
        elif ratio > 0.3:
            color = C.BYELLOW
        else:
            color = C.BRED
        return f"{color}{bar}{C.RESET} {current}/{maximum}"

    def _render_minimap(self, dungeon):
        lines = []
        lines.append(f"  {C.BOLD}MINIMAP{C.RESET}")
        lines.append(f"  {C.DIM}┌{'───┬' * 4}───┐{C.RESET}")
        for y in range(5):
            row = f"  {C.DIM}│{C.RESET}"
            for x in range(5):
                rid = dungeon.grid.get((x, y))
                room = dungeon.rooms.get(rid)
                if (x, y) == dungeon.position:
                    cell = C.BWHITE + C.BOLD + "@" + C.RESET
                elif room and room.visited:
                    cell = ROOM_SYMBOLS.get(room.room_type, C.WHITE + "." + C.RESET)
                else:
                    cell = C.DIM + "?" + C.RESET
                row += f" {cell} {C.DIM}│{C.RESET}"
            lines.append(row)
            if y < 4:
                lines.append(f"  {C.DIM}├{'───┼' * 4}───┤{C.RESET}")
        lines.append(f"  {C.DIM}└{'───┴' * 4}───┘{C.RESET}")
        return lines

    def _render_stats(self, player):
        lines = []
        lines.append(f"  {C.BOLD}HERO STATS{C.RESET}")
        lines.append(f"  HP  {self.hp_bar(player.hp, player.max_hp)}")
        lines.append(f"  {C.BYELLOW}Gold{C.RESET}    {player.gold:>4}g")
        lines.append(f"  {C.BRED}Attack{C.RESET}  {player.attack:>4}")
        lines.append(f"  {C.BBLUE}Defense{C.RESET} {player.defense:>4}")
        lines.append(f"  {C.DIM}Floor{C.RESET}   {player.floor:>4}")
        lines.append(f"  {C.DIM}Score{C.RESET}   {player.score:>4}")
        lines.append("")
        lines.append(f"  {C.BOLD}INVENTORY{C.RESET} ({len(player.inventory)}/10)")
        if player.inventory:
            for item in player.inventory[:8]:
                itype = item.get("type", "?")
                bonus = item.get("bonus", 0)
                color = {"potion": C.BGREEN, "weapon": C.BRED, "armor": C.BBLUE}.get(itype, C.WHITE)
                bonus_str = f"+{bonus}" if bonus else ""
                lines.append(f"  {color}▸{C.RESET} {item['name']:<20} {bonus_str}")
        else:
            lines.append(f"  {C.DIM}(empty){C.RESET}")
        return lines

    def render(self, dungeon, player, messages, room_desc=""):
        self.clear()
        room = dungeon.current_room()

        # Header
        rtype = room.room_type.upper()
        exits = " ".join(DIR_NAMES[d] for d in sorted(room.exits))
        print(f"  {C.BOLD}{C.BWHITE}[ {rtype} ROOM ]{C.RESET}  "
              f"{C.DIM}Exits: {exits or 'none'}{C.RESET}")
        self.print_divider()

        # Room description
        if room_desc:
            print(f"  {C.CYAN}{room_desc}{C.RESET}")
            print()

        # Enemies
        alive = [e for e in room.enemies if e.is_alive]
        if alive:
            print(f"  {C.BRED}{C.BOLD}ENEMIES:{C.RESET}")
            for e in alive:
                ratio = e.hp / e.max_hp
                bar = "█" * int(ratio * 10) + "░" * (10 - int(ratio * 10))
                color = C.BGREEN if ratio > 0.6 else C.BYELLOW if ratio > 0.3 else C.BRED
                print(f"    {C.BRED}▸ {e.name:<18}{C.RESET} HP: {color}{bar}{C.RESET} {e.hp}/{e.max_hp}  ATK:{e.attack}")
            print()

        # Items on ground
        if room.items:
            print(f"  {C.BYELLOW}ITEMS ON GROUND:{C.RESET}")
            for item in room.items:
                print(f"    {C.BYELLOW}▸{C.RESET} {item['name']}")
            print()

        self.print_divider()

        # Two-column layout: map | stats
        map_lines = self._render_minimap(dungeon)
        stat_lines = self._render_stats(player)

        max_rows = max(len(map_lines), len(stat_lines))
        map_lines  += [""] * (max_rows - len(map_lines))
        stat_lines += [""] * (max_rows - len(stat_lines))

        for ml, sl in zip(map_lines, stat_lines):
            pad = 34 - _visible_len(ml)
            print(ml + " " * max(pad, 2) + sl)

        self.print_divider()

        # Controls
        ctrl = (f"  {C.DIM}[WASD] Move  [F] Attack  [L] Loot  "
                f"[I] Inspect  [P] Potion  [Q] Quit{C.RESET}")
        print(ctrl)
        self.print_divider()

        # Message log
        print(f"  {C.BOLD}LOG{C.RESET}")
        for msg in messages[-self.MSG_LIMIT:]:
            print(f"  {msg}")
        print()

    def show_death(self, player, cause=""):
        self.clear()
        print(f"\n{C.BRED}{C.BOLD}")
        print("  ██████╗ ██╗███████╗██████╗ ")
        print("  ██╔══██╗██║██╔════╝██╔══██╗")
        print("  ██║  ██║██║█████╗  ██║  ██║")
        print("  ██║  ██║██║██╔══╝  ██║  ██║")
        print("  ██████╔╝██║███████╗██████╔╝")
        print(f"  ╚═════╝ ╚═╝╚══════╝╚═════╝ {C.RESET}")
        print()
        if cause:
            print(f"  {C.BYELLOW}{cause}{C.RESET}")
        print(f"  Floor reached : {player.floor}")
        print(f"  Gold collected: {player.gold}g")
        print(f"  Enemies slain : {player.enemies_killed}")
        print(f"  Final score   : {C.BWHITE}{player.score}{C.RESET}")
        print()
