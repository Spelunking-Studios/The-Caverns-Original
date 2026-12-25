# 𝕿𝖍𝖊 𝕮𝖆𝖛𝖊𝖗𝖓𝖘   
### A Pygame Game

A top down dungeon crawler ARPG with loadout options and terrifying creatures

Uses Tiled level designer.
https://www.mapeditor.org/

> * python 3.13+
> * pygame 2.0.1
> * PyTMX 3.30

## Usage

Make sure the packages are installed.
```bash
uv sync
```

and simply run the main file.

```bash
uv run main.py
```

## Developer Test Mode

Skip the intro, character select, and town hub to jump straight into a sandbox cavern with an in-memory `TestDelver` character (real saves are never modified) and all 55 concrete items in inventory (`TAB`):

```bash
uv run python main.py --test
uv run python main.py --test --depth 3 --seed 42 --invincible
uv run python main.py --test --room room1 --enemy FireBeetle
uv run python main.py --test --no-shader
```

You can also enable test mode via environment variable (`TEST_MODE=1`).

| Flag | Description |
| --- | --- |
| `--test` | Launch straight into the sandbox test cavern |
| `--depth N` | Starting procedural cavern depth (default: `1`) |
| `--seed S` | Fixed procedural generation seed |
| `--room NAME` | Load a specific Tiled room instead of a procedural cavern |
| `--enemy NAME` | Pre-select the enemy class spawned by `F4` |
| `--invincible` | Start with God Mode enabled (no HP or Hearth loss) |
| `--no-shader` | Disable the GLSL cavern wall shader (CPU fallback) |

### Test Mode Hotkeys

| Key | Action |
| --- | --- |
| `F1` | Toggle the test mode HUD panel |
| `F2` | Toggle God Mode (no HP/Hearth loss) |
| `F3` | Toggle physics collider debug draw |
| `F4` | Spawn the selected enemy at the mouse cursor |
| `F5` / `Shift+F5` | Cycle the selected enemy forward / backward |
| `F6` | Grant the Seal Key (unlock the exit portal) |
| `F7` / `Shift+F7` | Regenerate cavern (`Shift+F7` advances depth) |
| `F8` | Kill all enemies in the room |
| `F9` | Restore HP, Stamina, and Hearth to full |
| `F10` | Advance to the next cavern depth |
| `TAB` | Open inventory with all items |

## Building to an Executable

Make sure dev dependencies are installed in `uv`'s virtual environment:

```bash
uv sync --group dev
```

Then use the build script for your operating system (uses PyInstaller with `The Caverns.spec`):

```bash
# macOS (builds dist/The Caverns.app and dist/The-Caverns-macOS.zip)
./build.macos.sh

# Linux (builds dist/The Caverns)
./build.sh

# Windows
.\build.bat
```

Output artifacts are placed in the `dist` folder. Push to `main` / `antigravity` or tag `v*` to run the GitHub Actions CI build workflow (`.github/workflows/build.yml`).

## Generating a Microsoft Installer

1. Make sure you have [Inno Setup](https://jrsoftware.org/isinfo.php) installed
2. In a termianl, cd to the root of the project
3. Run `iscc .\the-caverns-installer.iss`
4. The generated installer file will be in the `dist` folder
