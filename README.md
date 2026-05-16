# Nitro Drops - Discord Nitro Checker & Generator

Professional Discord Nitro Code Checker & Generator with two versions: **Desktop GUI** and **Android CLI** (Pydroid / Termux).

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![CustomTkinter](https://img.shields.io/badge/Desktop-CustomTkinter-green)
![Android](https://img.shields.io/badge/Android-Pydroid%20%2F%20Termux-orange)

## Features

- **Code Generator** - Generate random Discord Nitro gift codes (24-character alphanumeric)
- **Multi-threaded Checker** - Check codes using optimized thread pool with configurable thread count
- **Live Activity Log** - Real-time log with timestamps and status icons
- **Progress Tracking** - Visual progress bar and stats counters (Valid, Invalid, Generated, Checked, Progress %)
- **Single Code Test** - Test individual codes instantly
- **Load Codes File** - Import codes from `.txt` files
- **Export Results** - Export valid codes to file
- **Stop Control** - Stop checking at any time (Ctrl+C on Android)

---

## Desktop Version (Windows / Linux / macOS)

### Requirements
- Python 3.10+
- `customtkinter` - Modern dark-themed GUI framework
- `requests` - HTTP library for Discord API calls
- System `tkinter` package (`sudo apt install python3-tk` on Linux)

### Installation & Usage

```bash
git clone https://github.com/nessbob57-ux/Nitrocheckeregen.git
cd Nitrocheckeregen
pip install -r requirements.txt
python main.py
```

---

## Android Version (Pydroid 3 / Termux)

A terminal-based (CLI) version with colored output, interactive menu, progress bar, and all the same features. No GUI dependencies needed.

### Pydroid 3

1. Instale o **Pydroid 3** na Play Store
2. Abra o Pydroid e vá em **Terminal**
3. Execute:
```bash
pip install requests
git clone https://github.com/nessbob57-ux/Nitrocheckeregen.git
cd Nitrocheckeregen
python android_main.py
```

> **Nota:** Se `git` nao estiver disponivel, baixe o ZIP do repositorio pelo navegador, extraia, e abra o `android_main.py` no Pydroid.

### Termux

1. Instale o **Termux** (F-Droid recomendado)
2. Execute:
```bash
pkg update && pkg install python git -y
pip install requests
git clone https://github.com/nessbob57-ux/Nitrocheckeregen.git
cd Nitrocheckeregen
python android_main.py
```

### Como usar (Android)

O app mostra um menu interativo no terminal:

```
  MENU:
  [1] Generate Codes
  [2] Load Codes from File
  [3] Check Codes
  [4] Test Single Code
  [5] Export Valid Codes
  [6] View Loaded Codes
  [0] Exit
```

1. **Gerar Codigos** - Escolha opcao `1`, defina a quantidade
2. **Carregar Arquivo** - Escolha opcao `2`, informe o caminho do arquivo `.txt`
3. **Checar Codigos** - Escolha opcao `3`, defina quantidade de threads
4. **Parar** - Pressione `Ctrl+C` durante a checagem para interromper
5. **Teste Individual** - Escolha opcao `4`, digite o codigo
6. **Exportar** - Escolha opcao `5` para salvar codigos validos
7. **Ver Codigos** - Escolha opcao `6` para listar codigos carregados

---

## Project Structure

```
Nitrocheckeregen/
  main.py                    # Desktop GUI entry point
  android_main.py            # Android CLI entry point
  requirements.txt           # Dependencies (desktop)
  nitro_checker/             # Desktop version (CustomTkinter GUI)
    __init__.py
    app.py                   # GUI application
    generator.py             # Code generation logic
    checker.py               # Multi-threaded code checker
    utils.py                 # Utility functions
  nitro_checker_cli/         # Android version (Terminal CLI)
    __init__.py
    app.py                   # Interactive CLI menu
    generator.py             # Code generation logic
    checker.py               # Multi-threaded code checker
```

## Architecture

- **Generator**: Creates random alphanumeric codes and saves them to timestamped files
- **Checker**: Uses `concurrent.futures.ThreadPoolExecutor` for parallel code verification via Discord's gift code API
- **Desktop GUI**: Built with CustomTkinter for a modern dark-themed desktop experience
- **Android CLI**: Terminal-based interactive menu with ANSI colors and progress bar
- **Threading**: Non-blocking operation with background threads for checking
