# TextTop

**Turn a cluttered desktop into a video game style menu.**

TextTop is a desktop application built with Python and PySide6 that replaces piles of icons and folders with a clean, animated list of your apps.

> Built on Windows. macOS compatibility has not been tested.

![TextTop demo](docs/demo.gif)

## Features

- **Text-based launcher:** open your apps from a list of names instead of icons.
- **Grouped submenus:** collect related apps under one entry, such as a “Games” menu.
- **Animations:** hover effects and text that waves as if it were under water.
- **Auto-hide:** the menu fades away after a few seconds without mouse activity over it and returns when you move over it.
- **Customization:** change colors, opacity, position, font size and animations.
- **Presets:** create, switch and delete saved setups.
- **In-app editor:** add, remove and reorder buttons and menus.

## Screenshots

![TextTop running on a desktop](docs/screenshot.png)

| Main settings | Button style | Buttons and menus |
| :---: | :---: | :---: |
| ![Main settings](docs/settings-main.png) | ![Style settings](docs/settings-style.png) | ![Button editor](docs/settings-buttons.png) |

## Getting started

You need Python 3 and Git.

```bash
git clone https://github.com/Frosty359/TextTop.git
cd TextTop
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python src/main.py
```

## Usage

1. Hover over the menu area to reveal your apps, then click one to launch it.
2. Click a group (for example, **Games**) to open its submenu, and **Back** to return.
3. Open **Settings** to change the text style, move the text, edit buttons or switch presets.

## How it works

- **Desktop overlay:** a frameless, translucent window that stays beneath other windows. A nearly transparent background lets it still detect the mouse.
- **Water effect:** each label is converted to a `QPainterPath`, and its points are shifted along a sine wave that a `QTimer` advances.
- **Auto-hide:** an application-wide event filter restarts a 5-second timer on mouse movement. When it expires, the buttons fade and slide out one after another.
- **Submenus:** pages in a `QStackedWidget`, built when first opened, then cached, with a history list for **Back**.
- **Settings:** colors, sizing and animation values are loaded from JSON and applied to the running buttons.

## Code overview

| Path | Contents |
| --- | --- |
| `src/main.py` | Application entry point |
| `src/ui/Buttons/` | Button styles, one package per style |
| `src/ui/settings/` | Settings screens: buttons, style, layout and presets |
| `src/ui/utils/` | Shared helpers |
| `config/` | Configuration files |

## Credits

Wallpapers, game-inspired styles and app names shown here belong to their respective owners. This is a personal, non-commercial project.
