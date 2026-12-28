# Knights Adventure

![Python 3.14](https://img.shields.io/badge/Python%203.14-3776AB?style=flat&logo=python&logoColor=white)
![Pygame](https://img.shields.io/badge/Pygame-239120?style=flat&logo=python&logoColor=white)
![2D RPG](https://img.shields.io/badge/2D%20RPG-8A2BE2?style=flat)
![Multiplayer](https://img.shields.io/badge/Multiplayer-0078D6?style=flat)
![Windows 10/11](https://img.shields.io/badge/Windows%2010%2F11-0078D6?style=flat&logo=windows&logoColor=white)
![Completed](https://img.shields.io/badge/Completed-brightgreen?style=flat)
![v1.1.0](https://img.shields.io/badge/v1.1.0-brightgreen?style=flat)

**Knights Adventure** is a 2D RPG with an AAA-inspired approach to architecture and system design, developed using **Python 3.14** and **Pygame**.
The project is focused on the Windows platform and is designed as a scalable game featuring multiplayer support, procedural world generation, and complex RPG mechanics.

## Screenshots

| Dagor in the village | Inventory and quick slots |
| :---: | :---: |
| [![Dagor in the village](docs/screenshots/village.png)](docs/screenshots/village.png) | [![Inventory and quick slots](docs/screenshots/inventory.png)](docs/screenshots/inventory.png) |

---

## Vision

The goal of this project is to explore and implement:

- Scalable 2D game architecture
- Procedural world generation
- Networked multiplayer systems
- Complex RPG mechanics (skills, quests, dialogue systems)
- Performance optimization in a Python-based environment

This project is developed as an **engineering-focused pet project / portfolio project**.

---

## Core Features

### Gameplay & Systems

- **Three character classes:** Mickeye, Dagor, and Magician
- **Skill trees, inventory, equipment, and consumable items**
- **Quest and dialogue systems**
- **Story-driven progression:** the King, the witch, and the sealed western castle
- **Three-phase boss encounter** with attack warnings and recovery windows
- **Two endings** with a final choice, an epilogue, and saved campaign progress
- **Point-blank combat:** attacks also hit enemies overlapping the player's body, including in LAN co-op

### World & Environment

- **Deterministic chunk-based terrain generation**
- **On-demand loading and unloading** of 16-column terrain chunks
- **World sizes:** 250, 500, or 1000 columns, with a height of 40 tiles
- **Biomes, caves, cities, villages, and environmental decoration**
- **Dynamic backgrounds, weather, and a day/night cycle**
- **NPCs, merchants, shops, and monsters**

### Multiplayer

- **LAN co-op** with a shared world seed and map size
- **20 Hz state synchronization** for players, enemies, loot, time, and campaign progress
- **Host-controlled world simulation** and enemy damage
- **Shared final boss encounter** and a synchronized ending
- **Player names, character animations, and text chat**

---

## Getting Started (Windows)

### Requirements

- Windows 10 / 11
- Python 3.14 for the source version
- Dependencies listed in `requirements.txt`: **pygame-ce** and **perlin-noise**

The regression suite is also tested on Python 3.12. `pygame-ce` provides the `pygame` import; do not install both Pygame distributions into the same environment.

### Installation

1. Download **`Knights_Adventure-v1.1.0-windows-x64.zip`** from [GitHub Releases](https://github.com/teri-farti/Knights_Adventure/releases/tag/v1.1.0).
2. Extract the complete archive, keeping the `_internal` folder beside the executable.
3. Launch `Knights_Adventure.exe`. The portable Windows version does **not** require Python or a separate installer.

Your `saves/` folder and `preferences.json` are stored beside the executable. To update an existing portable copy, transfer those files to the new game folder. The older v1.0.0 installer remains available under its original release.

### Run from Source

Run these commands in PowerShell:

```powershell
git clone https://github.com/teri-farti/Knights_Adventure.git
cd Knights_Adventure
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Launch the game from the repository directory so that its `assets/` paths resolve correctly. In PyCharm, select `.venv\Scripts\python.exe` as the project interpreter and the repository directory as the working directory.

### Repair a Broken Virtual Environment

If Python exits before loading the game with `Failed to import encodings module`, check `.venv\pyvenv.cfg`. The environment may reference a Python installation that was removed or moved.

Install Python 3.14, close processes using the old environment, and recreate it rather than copying interpreter files or changing `PYTHONPATH`:

```powershell
# Keep the old environment as a local backup.
Rename-Item -LiteralPath .venv -NewName .venv-backup
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Use a different backup name if `.venv-backup` already exists. Then reselect `.venv\Scripts\python.exe` in PyCharm.

---

## Controls

| Input | Action |
| --- | --- |
| A / D or Left / Right | Move |
| Shift | Run |
| Space | Jump |
| Left mouse button | Attack; repeated clicks change the attack type |
| Right mouse button | Defend; use or equip an item while the inventory is open |
| 1 through 0 | Use the corresponding quickbar slot |
| E | Interact, talk, or enter a building |
| T / Enter | Open multiplayer chat / send a message |
| Esc | Pause or go back |
| 1 / 2 | Choose an ending after the final battle |

The inventory, quest log, and skill tree are available through the buttons at the top of the screen. Ranged attacks are aimed with the mouse.

Drag items to swap inventory slots. Potions are consumed only when used, and are kept if the corresponding resource is already full. Weapons are equipped without being consumed or stacking their bonus repeatedly. In the skill constellation, select a node to inspect its prerequisites and effect, then click **Learn** or press **Enter**. Press **Esc** to return to the game.

[Preview the skill constellation](docs/images/skill-tree.png).

### Interface Language

Open **Settings** and select **English** or **Russian**. The language changes immediately across menus, the HUD, inventory, quests, dialogue, skill descriptions, combat warnings, and endings. The choice is stored locally in `preferences.json` and restored at the next launch. Player names, save names, and chat messages remain exactly as entered. Changing the language does not reset a game or alter save data.

---

## Multiplayer Setup

1. The host selects **Multiplayer > Create Server**, then creates a character and a world.
2. Other players select **Join**, enter the host's LAN IPv4 address, and choose a character. Use `127.0.0.1` for two instances on the same computer.
3. Allow inbound Python TCP connections on port **7777** in Windows Firewall. Internet play requires additional network or VPN configuration.

Enemies activate near any participant. When the host enters the final arena, living participants join the battle. The host leads the King's story conversations and makes the shared ending choice. Loot is shared; character statistics and inventories are individual.

This mode is intended for trusted local networks. Movement is client-controlled; authentication, anti-cheat, and host migration are not implemented. Leaving as the host ends the session. Local saves do not restore connected multiplayer sessions.

---

## Story & Boss Battle

Begin in the eastern capital and speak to the King inside the castle. Protect the road, defeat the witch in the middle of the world, and return to unlock the western castle. The current objective is displayed during play, and defeating the witch early still counts.

The final boss has three phases. Red warnings signal an incoming attack: retreat from a slash or jump over the ground wave, then counterattack during recovery. After winning, leave the hall to choose the fate of the seal and view the epilogue.

Campaign progress and the chosen ending are saved. Loading a completed campaign opens its epilogue. An unfinished boss encounter restarts when loaded. Legacy saves are migrated to the current terrain, including player, enemy, and building positions. Old NumPy scalar values are decoded without requiring NumPy to be installed; legacy terrain may still differ from the current generator.

### Save Management

The load screen lists manual saves and separate `_autosave` slots. Autosaving runs every **60 seconds** of active overworld/castle play and when the story advances. It does not overwrite the manual slot, save a dead character, or let a multiplayer guest overwrite the host's session. A short notice confirms each save.

Each row has a **Delete** button. Click it again to confirm, or press **Esc** to cancel. The list scrolls with the mouse wheel. Invalid save files display an error, and failed file decoding leaves the current game intact. Inventory slots, equipment, skill levels, and character upgrades persist across loading.

The save menu uses the main menu's background, black buttons, and white borders. [Preview the save menu](docs/images/save-menu.png).

---

## Performance & Validation

Terrain collision queries use nearby tiles, rendering skips off-screen terrain and decoration, and distant enemies suspend their AI. Source images and animation frames are cached. Enemy counts and projectile lifetimes are bounded, duplicate background updates were removed, and NumPy is no longer required.

A local world benchmark with seed `12345`, 250 columns, Python 3.12, and SDL's dummy driver produced these results. This measures individual operations, not full-game FPS:

| Metric | Before | After |
| --- | ---: | ---: |
| World creation | 244 ms | 33 ms |
| Active terrain tiles near the capital | 3844 | 1108 |
| Terrain collision query | 293 us | 10 us |
| World rendering | 1.92 ms | 0.27 ms |

Results depend on hardware and seed. Run the benchmark and regression suite from the repository root:

```powershell
.\.venv\Scripts\python.exe tools/benchmark_world.py --baseline 429331f
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The **45 regression tests** cover chunks, collisions, the witch, combat damage, castle transitions, loot, all three classes, campaign progression, legacy save compatibility, autosave separation, confirmed deletion, usable inventory items, equipment, persistent skill levels, language switching, and English UI coverage. Combat checks include enemies inside the player's body, both facing directions, the boss, one hit per swing, forward reach, and host-resolved co-op attacks. Network tests use real TCP sockets and two local game instances to check shared enemies, attacks, chat, disconnections, the arena, and the ending. Tests use SDL's dummy driver and do not require a visible window. GitHub Actions runs the suite on Windows with Python 3.12 and 3.14.

### Automated Playthrough Verification

An input bot completed the story and final boss on **Easy with Mickeye**, on seeds **12345** and **42**, reaching both ending choices. It uses ordinary movement, attacks, stamina, damage, and starting potions; it does not teleport, grant invulnerability, or set enemy health. These runs verify specific automated routes, rather than every seed, class, difficulty, or human control sequence. Results are stored in [the playthrough report](docs/validation/playthrough.json).

```powershell
.\.venv\Scripts\python.exe tools/verify_playthrough.py --seed 12345
.\.venv\Scripts\python.exe tools/verify_playthrough.py --seed 42 --ending guard
```

Regular enemies have approximately **18% less health** and **20% less damage**, with capped movement speed. They telegraph attacks, maintain ranged spacing, avoid shooting directly into nearby terrain, and react to ledges and height differences. Surface terrain is kept jumpable, and decoration is clipped to its surface tile.

Save files are stored in `saves/` using Python pickle. Load only your own save files.

---

## Building a Windows Release

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-build.txt
.\.venv\Scripts\python.exe tools/build_windows.py
```

The build produces a portable ZIP and `SHA256SUMS.txt` in `dist/1.1.0/`. It includes game assets and English translations, while excluding local saves and preferences. Before packaging, the executable is checked from a different working directory: all character classes, game screens, English UI, overlapping-enemy damage, and save/load must work.

---

## Technology Stack

![Python 3.14](https://img.shields.io/badge/Python%203.14-3776AB?style=flat&logo=python&logoColor=white)
![Pygame](https://img.shields.io/badge/Pygame-239120?style=flat&logo=python&logoColor=white)
![PyCharm](https://img.shields.io/badge/PyCharm-000000?style=flat&logo=pycharm&logoColor=white)
![Windows](https://img.shields.io/badge/Windows-0078D6?style=flat&logo=windows&logoColor=white)
![Git](https://img.shields.io/badge/Git-F05032?style=flat&logo=git&logoColor=white)
![GitHub](https://img.shields.io/badge/GitHub-181717?style=flat&logo=github&logoColor=white)

- **Language:** Python 3.14
- **Game Framework:** Pygame, provided by pygame-ce
- **Terrain Noise:** perlin-noise
- **IDE:** PyCharm
- **Platform:** Windows
- **Version Control:** Git + GitHub

---

## Assets & Legal Notice

At the current stage of development, the project uses **temporary placeholder assets**, including assets from:

### Kingdom Two Crowns
- Magic tower
- Blacksmith buildings
- Castle

### The Dark Queen of Mortholme
- Castle background artwork

> ⚠️ All third-party assets are used **strictly for non-commercial purposes** and will be **fully replaced with original assets** in future commercial versions. All rights belong to their respective owners.

---

## Roadmap

### Completed Improvements

- [x] Chunk-based procedural terrain generation
- [x] Collision, rendering, and asset-loading optimization
- [x] LAN co-op synchronization and connection fixes
- [x] Witch projectile and castle return-position fixes
- [x] Story progression, a three-phase boss, and two endings
- [x] Automated regression checks and CI
- [x] Legacy save loading, confirmed deletion, and automatic checkpoints
- [x] Usable inventory items and persistent equipment
- [x] Skill constellation interface and persistent upgrades
- [x] Enemy AI adjustments and automated full-story verification
- [x] Persistent Russian/English interface localization

### Planned Improvements

- [ ] Further performance profiling and optimization
- [ ] Multiplayer testing across separate computers and higher-latency networks
- [ ] Replacement of temporary placeholder assets
- [ ] Additional story content and side quests

---

## Project Status

![Completed](https://img.shields.io/badge/Completed-brightgreen?style=flat)

The project is complete and ready to play. Active development has concluded; the remaining roadmap items are optional ideas for future updates.

### Latest Release — v1.1.0

- Fixed attacks missing enemies that overlap the player, in both local and host-resolved co-op combat.
- Packaged the current chunk generation, LAN co-op, campaign, inventory, skill constellation, save management, and Russian/English interface for Windows.
- Added a verified portable build, SHA-256 checksums, and [release notes](docs/releases/v1.1.0.md).

---

## Support my projects

If you want to support the development, here are my crypto addresses:

![EVM](https://img.shields.io/badge/EVM%20(ETH%20%7C%20USDT%20%7C%20BNB%20%7C%20MATIC)-627EEA?style=flat&logo=ethereum&logoColor=white)  
`0x7a6D3A943fb0b83aeF9adfA01899a175daecbBBF`

![Solana](https://img.shields.io/badge/Solana%20(SOL)-9945FF?style=flat&logo=solana&logoColor=white)  
`3CAUvQYbE4kKQvaVErHvxBMPCxvvRYsYt4FpvdUZsYTq`

![TON](https://img.shields.io/badge/TON-0098EA?style=flat&logo=ton&logoColor=white)  
`UQDogqc3a9oA5nD5PUSBtkTqkOVMgHwLx5zGIYFQosZ68SBQ`

![TRON](https://img.shields.io/badge/TRON%20(TRC20)-EF0027?style=flat&logo=tron&logoColor=white)  
`TM8YHpAs9HUFF6MAPvukdUxqax233nRBQZ`

![Stellar](https://img.shields.io/badge/Stellar%20(XLM)-000000?style=flat&logo=stellar&logoColor=white)  
`GAQJG6576Q6OR3HPB6JDFN4K7VF4QH5YBLM6MXKZEEWKLNO6LJ72BQAZ`

![Bitcoin](https://img.shields.io/badge/Bitcoin%20(BTC)-F7931A?style=flat&logo=bitcoin&logoColor=white)  
`bc1qvu9vu6s9snfs5n7cytf2hqhkasg9qamwcyumpq`

---

## Developer

**teri-farti — tf_game**

[![Website](https://img.shields.io/badge/Website-000000?style=flat&logo=googlechrome&logoColor=white)](https://teri-farti.github.io/tf_game_page/)
[![GitHub](https://img.shields.io/badge/GitHub-181717?style=flat&logo=github&logoColor=white)](https://github.com/teri-farti)
