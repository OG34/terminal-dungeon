import os
import anthropic

MODEL = "claude-sonnet-4-20250514"

FALLBACK_ROOM = {
    "entrance": "The dungeon entrance looms before you, torches casting long shadows on the damp stone walls.",
    "normal":   "A cold stone chamber stretches before you. Shadows cling to every corner.",
    "monster":  "The air reeks of blood and rot. Something dangerous lurks within these walls.",
    "treasure": "Glittering objects catch the torchlight. This room holds forgotten riches.",
    "exit":     "A heavy iron door marks the passage deeper into the dungeon. Your heart quickens.",
}

FALLBACK_INTRO = (
    "You descend into the Terminal Dungeon, your torch the only light against the suffocating dark. "
    "Somewhere below, treasure and terror await in equal measure."
)


class ClaudeAI:
    def __init__(self):
        api_key = os.environ.get("ANTHROPIC_API_KEY")
        if api_key:
            self.client = anthropic.Anthropic(api_key=api_key)
        else:
            self.client = None

    def _ask(self, prompt: str) -> str:
        if not self.client:
            return ""
        try:
            msg = self.client.messages.create(
                model=MODEL,
                max_tokens=150,
                system=(
                    "You are the narrator for a dark dungeon roguelike game. "
                    "Write 2-3 sentences in present tense. Be atmospheric and concise. "
                    "No lists, no bullet points — flowing prose only."
                ),
                messages=[{"role": "user", "content": prompt}],
            )
            return msg.content[0].text.strip()
        except Exception:
            return ""

    def generate_intro(self) -> str:
        text = self._ask(
            "Write a 2-sentence dramatic intro for a new dungeon run. "
            "The hero just entered a dangerous dungeon seeking treasure."
        )
        return text or FALLBACK_INTRO

    def describe_room(self, room_type: str, exits: list, num_items: int, num_enemies: int) -> str:
        exits_str = ", ".join(exits) if exits else "none"
        prompt = (
            f"Describe a {room_type} room in a dungeon. "
            f"Exits: {exits_str}. "
            f"Items present: {num_items}. "
            f"Enemies present: {num_enemies}. "
            "2-3 sentences, atmospheric, present tense."
        )
        text = self._ask(prompt)
        return text or FALLBACK_ROOM.get(room_type, FALLBACK_ROOM["normal"])

    def inspect_room(self, room_type: str, enemies: list) -> str:
        enemy_names = ", ".join(e.name for e in enemies) if enemies else "none"
        prompt = (
            f"The hero inspects a {room_type} dungeon room. "
            f"Enemies visible: {enemy_names}. "
            "Describe what they notice in 2 sentences, present tense."
        )
        text = self._ask(prompt)
        return text or f"You scan the {room_type} room carefully. The shadows reveal little."
