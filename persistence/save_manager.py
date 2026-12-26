import json
from pathlib import Path

from config import MAX_ZOOM, MIN_ZOOM


class SaveManager:
    def __init__(self, save_path: str = "save_state.json") -> None:
        self.save_path = Path(save_path)

    def save(self, seed: str, player_x: float, player_y: float, zoom: float) -> None:
        data = {
            "seed": str(seed),
            "player_x": float(player_x),
            "player_y": float(player_y),
            "zoom": float(zoom),
        }
        self.save_path.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def load(self) -> dict[str, str | float] | None:
        if not self.save_path.exists():
            return None
        try:
            raw = json.loads(self.save_path.read_text(encoding="utf-8"))
            if not isinstance(raw, dict):
                return None
            seed = str(raw["seed"])
            player_x = float(raw["player_x"])
            player_y = float(raw["player_y"])
            zoom = max(MIN_ZOOM, min(MAX_ZOOM, float(raw.get("zoom", 1.0))))
            return {
                "seed": seed,
                "player_x": player_x,
                "player_y": player_y,
                "zoom": zoom,
            }
        except (OSError, ValueError, KeyError, TypeError):
            return None
