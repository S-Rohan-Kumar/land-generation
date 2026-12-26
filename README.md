# Infinite World Generator

An interactive 2D infinite procedural world generator built with **Python**, **Pygame**, **NumPy**, and **OpenSimplex**. Features deterministic seed-based biomes, chunk streaming, smooth camera zoom, debug overlays, and local JSON save/load.

---

## Features

- **Deterministic Seed System:** Any text or numeric seed is hashed via SHA-256 (`SeedManager`) into stable 31-bit integer sub-seeds (`"elevation"`, `"temperature"`, `"moisture"`), ensuring identical terrain across application restarts.
- **Multi-Field Coherent Noise:** Uses 4-octave 2D Simplex noise (`NoiseGenerator`) normalized to `[0.0, 1.0]`, with vectorized chunk sampling via `opensimplex.noise2array` and NumPy.
- **9-Biome Classification:** Combines elevation, altitude-cooled temperature, and moisture into 9 distinct biomes with shaded pixel-art tiles and subtle 1px tile borders.
- **Infinite Chunk Streaming:** Divides the world into `32 × 32` tile (`512 × 512` pixel) chunks using floor division (`//`) so negative world coordinates work seamlessly without gaps or overlaps.
- **Performance & Caching:** Pre-renders each chunk to a hardware-aligned Pygame surface, caches zoom-scaled surfaces per chunk, skips off-screen chunks (frustum culling), streams new chunks incrementally (`max_new_chunks=1` per frame), and evicts distant chunks beyond `MAX_ACTIVE_CHUNKS`.
- **Smooth Player & Camera:** Frame-rate-independent `WASD`/Arrow movement with diagonal normalization, exponential camera smoothing, and mouse-wheel zoom (`0.50x`–`3.00x`).
- **Interactive UI & Debug Overlay:** Live display of active seed, player coordinates, current biome, elevation, temperature, moisture, zoom level, FPS, active chunk count, and toggleable chunk boundaries.
- **Local Persistence:** Automatically restores your last seed, player position, and zoom level from `save_state.json` on startup, and saves on `F5` or clean exit.

---

## Tech Stack

- **Python 3.12+**
- **Pygame** (`pygame` or `pygame-ce` as a drop-in replacement on Python 3.14+)
- **NumPy** (chunk environmental arrays and vectorized grid processing)
- **OpenSimplex** (deterministic 2D Simplex noise)

---

## Project Structure

```text
land generator/
├── main.py                      # Game loop, input handling, world/UI wiring
├── config.py                    # Window, chunk, player, and zoom constants
├── requirements.txt             # Python dependencies
├── README.md                    # Project documentation
├── save_state.json              # Local save file (created automatically on save/exit)
├── core/
│   ├── camera.py                # World-to-screen transforms, smooth follow, zoom
│   └── world_manager.py         # Chunk coordinates, streaming, caching, eviction
├── generation/
│   ├── seed_manager.py          # SHA-256 deterministic seed derivation
│   ├── noise_generator.py       # Multi-octave Simplex noise (scalar + vectorized grid)
│   ├── terrain_generator.py     # Elevation-only terrain classifier
│   └── biome_generator.py       # Elevation, temperature, moisture & biome rules
├── world/
│   └── chunk.py                 # 32x32 Chunk data, tile shading, cached surfaces
├── rendering/
│   └── ui_renderer.py           # HUD, debug overlay, chunk grid, seed prompt, help bar
├── entities/
│   └── player.py                # Normalized delta-time player movement and marker
├── persistence/
│   └── save_manager.py          # JSON save/load with validation and fallback
└── tests/
    └── test_world.py            # Unit tests for determinism, coordinates, biomes, save/load
```

---

## Architecture Overview

1. **Generation Layer (`generation/`):** Pure math and data—independent of Pygame. Given a seed and global `(wx, wy)` coordinates, it computes elevation, temperature, moisture, and biome classifications.
2. **World & Chunk Layer (`world/`, `core/world_manager.py`):** Maps world tile `(wx, wy)` to `(chunk_x, chunk_y)` via floor division (`wx // 32`, `wy // 32`), generates chunks from global coordinates so borders match seamlessly, caches surfaces, and evicts the farthest chunks when exceeding `MAX_ACTIVE_CHUNKS`.
3. **Player & Camera (`entities/player.py`, `core/camera.py`):** Tracks player position in world-tile units and transforms world coordinates to screen pixels with zoom centered on the camera.
4. **Rendering (`rendering/ui_renderer.py`, `main.py`):** Blits only on-screen chunks and draws the minimal HUD/debug overlay separately.
5. **Persistence (`persistence/save_manager.py`):** Serializes only `seed`, `player_x`, `player_y`, and `zoom` to JSON—terrain never needs to be saved because it is 100% deterministic.

---

## Biome Rules & Thresholds

Biomes are classified in priority order (`generation/biome_generator.py`):

| Condition | Biome |
| :--- | :--- |
| `elevation < 0.30` | `deep_ocean` |
| `0.30 <= elevation < 0.38` | `shallow_water` |
| `0.38 <= elevation < 0.44` | `beach` |
| `elevation >= 0.70` and `temperature < 0.46` | `snowy_mountains` |
| `elevation >= 0.70` and `temperature >= 0.46` | `rocky_mountains` |
| `0.60 <= elevation < 0.70` | `rocky_hills` |
| `0.44 <= elevation < 0.60` and `moisture < 0.42` | `desert` |
| `0.44 <= elevation < 0.60` and `moisture >= 0.54` | `forest` |
| `0.44 <= elevation < 0.60` and `0.42 <= moisture < 0.54` | `grassland` |

*(Temperature is cooled at higher altitudes: `temperature = max(0.0, raw_temp - max(0.0, elevation - 0.50) * 0.65)`.)*

---

## Setup (Windows PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

---

## Running the Application

```powershell
python main.py
```

---

## Controls

| Input | Action |
| :--- | :--- |
| `W / A / S / D` or Arrow Keys | Move player (frame-rate independent) |
| `Mouse Wheel` | Zoom in / out (`0.50x` – `3.00x`) |
| `R` | Generate a new random seed and reset to `(0, 0)` |
| `Enter` | Open seed input (`Enter` to apply, `ESC` to cancel) |
| `F3` | Toggle debug info (`Elev`, `Temp`, `Moist`, `Chunks`) & chunk grid |
| `F5` | Manually save current seed, position, and zoom |
| `H` | Toggle bottom controls help bar |
| `ESC` | Save state and quit |

---

## Configuration (`config.py`)

| Constant | Default | Description |
| :--- | :--- | :--- |
| `SCREEN_WIDTH` / `SCREEN_HEIGHT` | `1024` / `768` | Application window size in pixels |
| `FPS` | `60` | Target frame rate |
| `TILE_SIZE` | `16` | Tile size in pixels |
| `CHUNK_SIZE` | `32` | Chunk width and height in tiles (`512 × 512` px) |
| `RENDER_RADIUS` | `2` | Active chunk radius around camera (`5 × 5` grid) |
| `MAX_ACTIVE_CHUNKS` | `64` | Maximum cached chunks before distant eviction |
| `PLAYER_SPEED` | `15.0` | Movement speed in tiles per second |
| `MIN_ZOOM` / `MAX_ZOOM` | `0.5` / `3.0` | Clamped zoom bounds |

---

## Save File Format (`save_state.json`)

```json
{
  "seed": "earth-01",
  "player_x": 0.0,
  "player_y": 0.0,
  "zoom": 1.0
}
```

Missing or corrupted save files are handled gracefully by falling back to a default `"earth-01"` world at `(0.0, 0.0)`.

---

## Running Tests

```powershell
python -m unittest discover -s tests -v
```

The test suite (`tests/test_world.py`) verifies:
- Deterministic SHA-256 seed derivation and uniqueness across salts/seeds
- Scalar vs. vectorized `sample_grid` noise equivalence and `[0.0, 1.0]` bounds
- Floor-division chunk and local coordinate mapping for negative coordinates
- Biome classification rules
- Cross-instance world reproducibility
- `SaveManager` JSON round-trip and corrupt/missing file handling
