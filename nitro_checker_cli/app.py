import os
import sys
import threading
import signal
from datetime import datetime

from nitro_checker_cli.checker import CheckResult, CheckerStats, NitroChecker
from nitro_checker_cli.generator import generate_codes, load_codes_from_file, save_codes_to_file


COLORS = {
    "reset": "\033[0m",
    "bold": "\033[1m",
    "red": "\033[91m",
    "green": "\033[92m",
    "yellow": "\033[93m",
    "blue": "\033[94m",
    "magenta": "\033[95m",
    "cyan": "\033[96m",
    "white": "\033[97m",
    "bg_dark": "\033[40m",
    "bg_blue": "\033[44m",
    "bg_green": "\033[42m",
    "bg_red": "\033[41m",
    "bg_yellow": "\033[43m",
}


def c(text: str, color: str) -> str:
    return f"{COLORS.get(color, '')}{text}{COLORS['reset']}"


def timestamp() -> str:
    return datetime.now().strftime("%H:%M:%S")


def clear_screen() -> None:
    os.system("clear" if os.name != "nt" else "cls")


def print_banner() -> None:
    clear_screen()
    print(c("=" * 60, "cyan"))
    print(c("  NITRO DROPS - Discord Nitro Checker & Generator", "bold"))
    print(c("  Android Edition (Pydroid / Termux)", "cyan"))
    print(c("=" * 60, "cyan"))
    print()


def print_stats(stats: CheckerStats, generated: int) -> None:
    valid_str = c(f" VALID: {stats.valid} ", "bold") if stats.valid == 0 else c(f" VALID: {stats.valid} ", "green")
    invalid_str = c(f" INVALID: {stats.invalid} ", "red")
    gen_str = c(f" GENERATED: {generated} ", "yellow")
    checked_str = c(f" CHECKED: {stats.checked} ", "blue")
    progress_str = c(f" PROGRESS: {stats.progress:.1f}% ", "magenta")

    print(f"\n{valid_str} | {invalid_str} | {gen_str} | {checked_str} | {progress_str}")


def print_progress_bar(progress: float, width: int = 40) -> None:
    filled = int(width * progress / 100)
    bar = c("█" * filled, "green") + c("░" * (width - filled), "white")
    print(f"\r  [{bar}] {c(f'{progress:.1f}%', 'cyan')}", end="", flush=True)


def save_valid_codes(codes: list[str], directory: str = "results") -> str:
    os.makedirs(directory, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    filepath = os.path.join(directory, f"valid_codes_{ts}.txt")
    with open(filepath, "w", encoding="utf-8") as f:
        for code in codes:
            f.write(code + "\n")
    return filepath


class NitroDropsCLI:
    def __init__(self) -> None:
        self._codes: list[str] = []
        self._valid_codes: list[str] = []
        self._generated_count = 0
        self._checker = NitroChecker(
            on_result=self._on_result,
            on_progress=self._on_progress,
            on_log=self._on_log,
        )
        self._checking = False

    def _on_log(self, message: str) -> None:
        print(f"  [{c(timestamp(), 'cyan')}] {message}")

    def _on_result(self, result: CheckResult) -> None:
        if result.valid:
            self._valid_codes.append(result.code)
            print(f"\n  [{c(timestamp(), 'cyan')}] {c('VALID CODE FOUND:', 'green')} {c(result.gift_url, 'bold')}")
            print(f"  [{c(timestamp(), 'cyan')}] {c('Valid code saved!', 'green')}")
        else:
            stats = self._checker.stats
            if stats.invalid % 10 == 0 and stats.invalid > 0:
                print(f"\r  [{c(timestamp(), 'cyan')}] {c(f'Invalid codes: {stats.invalid}', 'red')}")

    def _on_progress(self, stats: CheckerStats) -> None:
        print_progress_bar(stats.progress)

    def run(self) -> None:
        while True:
            print_banner()
            print_stats(self._checker.stats, self._generated_count)

            print(f"\n{c('  MENU:', 'bold')}")
            print(f"  {c('[1]', 'yellow')} Generate Codes")
            print(f"  {c('[2]', 'yellow')} Load Codes from File")
            print(f"  {c('[3]', 'yellow')} Check Codes")
            print(f"  {c('[4]', 'yellow')} Test Single Code")
            print(f"  {c('[5]', 'yellow')} Export Valid Codes")
            print(f"  {c('[6]', 'yellow')} View Loaded Codes")
            print(f"  {c('[0]', 'red')} Exit")

            codes_info = c(f"{len(self._codes)} codes loaded", "green") if self._codes else c("No codes loaded", "red")
            valid_info = c(f"{len(self._valid_codes)} valid found", "green") if self._valid_codes else ""
            print(f"\n  Status: {codes_info}  {valid_info}")

            choice = input(f"\n  {c('>', 'cyan')} Choose option: ").strip()

            if choice == "1":
                self._generate_codes()
            elif choice == "2":
                self._load_codes()
            elif choice == "3":
                self._check_codes()
            elif choice == "4":
                self._test_single()
            elif choice == "5":
                self._export_valid()
            elif choice == "6":
                self._view_codes()
            elif choice == "0":
                print(f"\n  {c('Goodbye!', 'cyan')}")
                break
            else:
                print(f"\n  {c('Invalid option. Try again.', 'red')}")
                input("  Press Enter to continue...")

    def _generate_codes(self) -> None:
        print(f"\n{c('  GENERATE CODES', 'bold')}")
        print(c("  " + "-" * 40, "cyan"))

        try:
            count = int(input(f"  {c('>', 'cyan')} How many codes? [50]: ").strip() or "50")
        except ValueError:
            count = 50

        print(f"\n  Generating {count} codes...")
        codes = generate_codes(count)
        filepath = save_codes_to_file(codes)
        self._codes = codes
        self._generated_count += count

        print(f"  {c('Done!', 'green')} Generated {c(str(count), 'bold')} codes")
        print(f"  Saved to: {c(filepath, 'cyan')}")
        print(f"  Codes loaded and ready to check")
        input("\n  Press Enter to continue...")

    def _load_codes(self) -> None:
        print(f"\n{c('  LOAD CODES FROM FILE', 'bold')}")
        print(c("  " + "-" * 40, "cyan"))

        filepath = input(f"  {c('>', 'cyan')} Enter file path: ").strip()
        if not filepath:
            print(f"  {c('No file path provided.', 'red')}")
            input("  Press Enter to continue...")
            return

        if not os.path.exists(filepath):
            print(f"  {c('File not found!', 'red')} {filepath}")
            input("  Press Enter to continue...")
            return

        try:
            self._codes = load_codes_from_file(filepath)
            print(f"  {c('Done!', 'green')} Loaded {c(str(len(self._codes)), 'bold')} codes from {os.path.basename(filepath)}")
        except Exception as e:
            print(f"  {c(f'Error: {e}', 'red')}")

        input("\n  Press Enter to continue...")

    def _check_codes(self) -> None:
        if not self._codes:
            print(f"\n  {c('No codes loaded!', 'red')} Generate or load codes first.")
            input("  Press Enter to continue...")
            return

        print(f"\n{c('  CHECK CODES', 'bold')}")
        print(c("  " + "-" * 40, "cyan"))
        print(f"  Codes to check: {c(str(len(self._codes)), 'bold')}")

        try:
            threads = int(input(f"  {c('>', 'cyan')} Thread count? [15]: ").strip() or "15")
        except ValueError:
            threads = 15

        self._checker.max_threads = threads
        self._valid_codes = []

        print(f"\n  {c('Starting checker...', 'yellow')} (Press Ctrl+C to stop)\n")

        stop_flag = threading.Event()

        original_handler = signal.getsignal(signal.SIGINT)

        def handle_interrupt(signum: int, frame: object) -> None:
            print(f"\n\n  {c('Stopping...', 'yellow')}")
            self._checker.stop()
            stop_flag.set()

        signal.signal(signal.SIGINT, handle_interrupt)

        try:
            results = self._checker.check_codes(self._codes)

            print(f"\n\n  {c('=' * 40, 'cyan')}")
            stats = self._checker.stats
            if stop_flag.is_set():
                print(f"  {c('Checking stopped by user!', 'yellow')}")
            else:
                print(f"  {c('Checking completed!', 'green')}")

            print(f"  Valid:   {c(str(stats.valid), 'green')}")
            print(f"  Invalid: {c(str(stats.invalid), 'red')}")
            print(f"  Checked: {c(str(stats.checked), 'blue')} / {stats.total}")

            if self._valid_codes:
                filepath = save_valid_codes(self._valid_codes)
                print(f"\n  {c('Valid codes saved to:', 'green')} {filepath}")

        finally:
            signal.signal(signal.SIGINT, original_handler)

        input("\n  Press Enter to continue...")

    def _test_single(self) -> None:
        print(f"\n{c('  SINGLE CODE TEST', 'bold')}")
        print(c("  " + "-" * 40, "cyan"))

        code = input(f"  {c('>', 'cyan')} Enter code (24 chars): ").strip()
        if not code:
            print(f"  {c('No code provided.', 'red')}")
            input("  Press Enter to continue...")
            return

        print(f"  Testing: {c(code, 'cyan')}...")
        result = self._checker.check_single(code)

        if result.valid:
            print(f"\n  {c('VALID CODE FOUND!', 'green')}")
            print(f"  Gift URL: {c(result.gift_url, 'bold')}")
            self._valid_codes.append(result.code)
        else:
            print(f"\n  {c('Invalid code', 'red')} (status: {result.status_code})")

        input("\n  Press Enter to continue...")

    def _export_valid(self) -> None:
        print(f"\n{c('  EXPORT VALID CODES', 'bold')}")
        print(c("  " + "-" * 40, "cyan"))

        if not self._valid_codes:
            print(f"  {c('No valid codes to export.', 'red')}")
            input("  Press Enter to continue...")
            return

        filepath = save_valid_codes(self._valid_codes)
        print(f"  {c('Exported!', 'green')} {len(self._valid_codes)} valid codes saved to:")
        print(f"  {c(filepath, 'cyan')}")
        input("\n  Press Enter to continue...")

    def _view_codes(self) -> None:
        print(f"\n{c('  LOADED CODES', 'bold')}")
        print(c("  " + "-" * 40, "cyan"))

        if not self._codes:
            print(f"  {c('No codes loaded.', 'red')}")
        else:
            show_count = min(len(self._codes), 20)
            for i, code in enumerate(self._codes[:show_count], 1):
                print(f"  {c(f'{i:3d}.', 'cyan')} {code}")
            if len(self._codes) > show_count:
                print(f"  ... and {len(self._codes) - show_count} more codes")
            print(f"\n  Total: {c(str(len(self._codes)), 'bold')} codes loaded")

        input("\n  Press Enter to continue...")


def run_cli() -> None:
    app = NitroDropsCLI()
    app.run()
