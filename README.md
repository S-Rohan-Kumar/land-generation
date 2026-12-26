# Infinite World Generator

An interactive 2D procedural world generator built with **Python**, **Pygame**, **NumPy**, and **OpenSimplex**. Explore an infinite, deterministic world with seamless chunk streaming, multi-field biomes, smooth zoom, and local save/load persistence.

## Features

- **Deterministic Seed System:** Any text or numeric seed hashes via SHA-256 into reproducible worlds across restarts.
- **Multi-Field Biome Generation:** Combines 4-octave Simplex elevation, altitude-cooled temperature, and moisture into 9 biomes (`deep_ocean`, `shallow_water`, `beach`, `desert`, `grassland`, `forest`, `rocky_hills`, `rocky_mountains`, `snowy_mountains`).
- **Infinite Chunk Streaming:** Divides the world into `32 × 32` tile (`512 × 512` pixel) chunks with floor-division support for negative coordinates, vectorized NumPy noise generation, frame-budgeted loading, and distance-based chunk eviction.
- **Interactive Camera & Player:** Frame-rate-independent `WASD`/Arrow movement, mouse-wheel zoom (`0.50x`–`3.00x`), and crisp shaded pixel-art tiles.
- **Live Seed & Debug UI:** Randomize seeds, type custom seeds in-app, inspect live environmental values, and toggle chunk borders/FPS.
- **Local Persistence:** Automatically saves/restores your seed, position, and zoom level to `save_state.json`.

## Project Structure

```text
land generator/
├── main.py
├── config.py
├── requirements.txt
├── core/
│   ├── camera.py
│   └── world_manager.py
├── generation/
│   ├── biome_generator.py
│   ├── noise_generator.py
│   ├── seed_manager.py
│   └── terrain_generator.py
├── world/
│   └── chunk.py
├── rendering/
│   └── ui_renderer.py
├── entities/
│   └── player.py
├── persistence/
│   └── save_manager.py
└── tests/
    └── test_world.py
```

## Setup (Windows PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

*(Note: If using Python 3.14 where standard `pygame` lacks a pre-built wheel, `pygame-ce` is a drop-in replacement.)*

## Running the App

```powershell
python main.py
```

## Controls

| Input | Action |
| :--- | :--- |
| `W / A / S / D` or Arrow Keys | Move player |
| `Mouse Wheel` | Zoom in / out |
| `R` | Generate new random seed |
| `Enter` | Type a custom seed (`Enter` to apply, `ESC` to cancel) |
| `F3` | Toggle debug overlay & chunk borders |
| `H` | Toggle bottom help bar |
| `F5` | Save world state manually |
| `ESC` | Save and quit |

## Running Tests

```powershell
python -m unittest discover -s tests -v
```
