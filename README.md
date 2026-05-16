# Nitro Drops - Discord Nitro Checker & Generator

Professional Discord Nitro Code Checker & Generator with a dark-themed desktop GUI.

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![CustomTkinter](https://img.shields.io/badge/GUI-CustomTkinter-green)

## Features

- **Code Generator** - Generate random Discord Nitro gift codes (24-character alphanumeric)
- **Multi-threaded Checker** - Check codes using optimized thread pool with configurable thread count
- **Live Activity Log** - Real-time console-style log with timestamps and status icons
- **Progress Tracking** - Visual progress bar and stats counters (Valid, Invalid, Generated, Checked, Progress %)
- **Single Code Test** - Test individual codes instantly
- **Load Codes File** - Import codes from `.txt` files
- **Export Results** - Export valid codes to file
- **Stop Control** - Stop checking at any time
- **Dark Theme** - Professional dark UI inspired by Relia Drops

## Requirements

- Python 3.10+
- `customtkinter` - Modern dark-themed GUI framework
- `requests` - HTTP library for Discord API calls

## Installation

```bash
# Clone the repository
git clone https://github.com/nessbob57-ux/Nitrocheckeregen.git
cd Nitrocheckeregen

# Install dependencies
pip install -r requirements.txt
```

## Usage

```bash
python main.py
```

### How to Use

1. **Generate Codes** - Set the number of codes and click "GENERATE CODES"
2. **Load Codes** - Or load existing codes from a `.txt` file using "Load Codes File"
3. **Check Codes** - Set thread count and click "CHECK" to start multi-threaded checking
4. **Monitor Progress** - Watch the live log and progress bar for real-time updates
5. **Stop** - Click "STOP" to halt checking at any time
6. **Export** - Click "Export" to save valid codes to a file
7. **Single Test** - Enter a single code and click "Test Code" for instant verification

## Project Structure

```
Nitrocheckeregen/
  main.py                  # Entry point
  requirements.txt         # Dependencies
  nitro_checker/
    __init__.py
    app.py                 # Main GUI application (CustomTkinter)
    generator.py           # Code generation logic
    checker.py             # Multi-threaded code checker
    utils.py               # Utility functions (logging, file I/O)
```

## Architecture

- **Generator**: Creates random alphanumeric codes and saves them to timestamped files
- **Checker**: Uses `concurrent.futures.ThreadPoolExecutor` for parallel code verification via Discord's gift code API
- **GUI**: Built with CustomTkinter for a modern dark-themed desktop experience
- **Threading**: Non-blocking UI with background threads for checking operations
