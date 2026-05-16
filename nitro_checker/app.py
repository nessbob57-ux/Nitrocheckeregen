import os
import threading
from tkinter import filedialog

import customtkinter as ctk

from nitro_checker.checker import CheckResult, CheckerStats, NitroChecker
from nitro_checker.generator import generate_codes, load_codes_from_file, save_codes_to_file
from nitro_checker.utils import format_log_entry, save_valid_codes

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class StatsBar(ctk.CTkFrame):
    def __init__(self, parent: ctk.CTkFrame) -> None:
        super().__init__(parent, fg_color="transparent")

        self.valid_label = self._create_stat_box("VALID", "0", "#2ecc71")
        self.invalid_label = self._create_stat_box("INVALID", "0", "#e74c3c")
        self.generated_label = self._create_stat_box("GENERATED", "0", "#f1c40f")
        self.checked_label = self._create_stat_box("CHECKED", "0", "#3498db")
        self.progress_label = self._create_stat_box("PROGRESS", "0%", "#e67e22")

    def _create_stat_box(
        self, title: str, value: str, color: str
    ) -> ctk.CTkLabel:
        frame = ctk.CTkFrame(self, fg_color=color, corner_radius=8, width=100, height=55)
        frame.pack(side="left", padx=4, pady=4)
        frame.pack_propagate(False)

        ctk.CTkLabel(
            frame, text=title, font=("Segoe UI", 10, "bold"),
            text_color="white",
        ).pack(pady=(4, 0))

        value_label = ctk.CTkLabel(
            frame, text=value, font=("Segoe UI", 18, "bold"),
            text_color="white",
        )
        value_label.pack(pady=(0, 4))
        return value_label

    def update_stats(
        self,
        valid: int = 0,
        invalid: int = 0,
        generated: int = 0,
        checked: int = 0,
        progress: float = 0.0,
    ) -> None:
        self.valid_label.configure(text=str(valid))
        self.invalid_label.configure(text=str(invalid))
        self.generated_label.configure(text=str(generated))
        self.checked_label.configure(text=str(checked))
        self.progress_label.configure(text=f"{progress:.1f}%")


class NitroCheckerApp(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()

        self.title("Nitro Drops - Discord Nitro Checker & Generator")
        self.geometry("1100x720")
        self.minsize(900, 600)
        self.configure(fg_color="#1a1a2e")

        self._codes: list[str] = []
        self._valid_codes: list[str] = []
        self._generated_count = 0
        self._checker = NitroChecker(
            on_result=self._on_check_result,
            on_progress=self._on_check_progress,
            on_log=self._add_log,
        )

        self._build_ui()

    def _build_ui(self) -> None:
        header = ctk.CTkFrame(self, fg_color="#16213e", corner_radius=0, height=80)
        header.pack(fill="x", padx=0, pady=0)
        header.pack_propagate(False)

        title_frame = ctk.CTkFrame(header, fg_color="transparent")
        title_frame.pack(side="left", padx=20, pady=10)

        ctk.CTkLabel(
            title_frame,
            text="Nitro Drops - Nitro Checker Pro",
            font=("Segoe UI", 22, "bold"),
            text_color="#e0e0e0",
        ).pack(anchor="w")
        ctk.CTkLabel(
            title_frame,
            text="Professional Discord Nitro Code Checker & Generator",
            font=("Segoe UI", 11),
            text_color="#888888",
        ).pack(anchor="w")

        self.stats_bar = StatsBar(header)
        self.stats_bar.pack(side="right", padx=20, pady=10)

        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=10, pady=10)

        left_panel = ctk.CTkFrame(content, fg_color="transparent", width=340)
        left_panel.pack(side="left", fill="y", padx=(0, 10))
        left_panel.pack_propagate(False)

        right_panel = ctk.CTkFrame(content, fg_color="transparent")
        right_panel.pack(side="left", fill="both", expand=True)

        self._build_left_panel(left_panel)
        self._build_right_panel(right_panel)

        self.status_bar = ctk.CTkFrame(self, fg_color="#16213e", corner_radius=0, height=35)
        self.status_bar.pack(fill="x", padx=0, pady=0)
        self.status_bar.pack_propagate(False)

        self.status_label = ctk.CTkLabel(
            self.status_bar, text="Ready", font=("Segoe UI", 11),
            text_color="#888888",
        )
        self.status_label.pack(side="left", padx=15, pady=5)

        self.status_time = ctk.CTkLabel(
            self.status_bar, text="", font=("Segoe UI", 11),
            text_color="#888888",
        )
        self.status_time.pack(side="right", padx=15, pady=5)

    def _build_left_panel(self, parent: ctk.CTkFrame) -> None:
        load_frame = ctk.CTkFrame(parent, fg_color="#16213e", corner_radius=12)
        load_frame.pack(fill="x", pady=(0, 10))

        self.load_btn = ctk.CTkButton(
            load_frame, text="Load Codes File", font=("Segoe UI", 13, "bold"),
            fg_color="#3b5998", hover_color="#4a69ad", height=40,
            command=self._load_codes_file,
        )
        self.load_btn.pack(fill="x", padx=15, pady=(15, 5))

        self.loaded_label = ctk.CTkLabel(
            load_frame, text="No codes loaded", font=("Segoe UI", 11),
            text_color="#888888",
        )
        self.loaded_label.pack(padx=15, pady=(0, 15))

        test_frame = ctk.CTkFrame(parent, fg_color="#16213e", corner_radius=12)
        test_frame.pack(fill="x", pady=(0, 10))

        ctk.CTkLabel(
            test_frame, text="Single Code Test", font=("Segoe UI", 14, "bold"),
            text_color="#e0e0e0",
        ).pack(padx=15, pady=(15, 5), anchor="w")

        self.single_entry = ctk.CTkEntry(
            test_frame, placeholder_text="Enter code (24 characters)",
            font=("Segoe UI", 12), height=38,
            fg_color="#0f3460", border_color="#1a1a2e",
        )
        self.single_entry.pack(fill="x", padx=15, pady=5)

        self.test_btn = ctk.CTkButton(
            test_frame, text="Test Code", font=("Segoe UI", 13, "bold"),
            fg_color="#f39c12", hover_color="#e67e22", text_color="#1a1a2e",
            height=38, command=self._test_single_code,
        )
        self.test_btn.pack(fill="x", padx=15, pady=(5, 15))

        control_frame = ctk.CTkFrame(parent, fg_color="#16213e", corner_radius=12)
        control_frame.pack(fill="x", pady=(0, 10))

        ctk.CTkLabel(
            control_frame, text="Control Panel", font=("Segoe UI", 14, "bold"),
            text_color="#e0e0e0",
        ).pack(padx=15, pady=(15, 5), anchor="w")

        self.gen_btn = ctk.CTkButton(
            control_frame, text="GENERATE CODES",
            font=("Segoe UI", 13, "bold"),
            fg_color="#f1c40f", hover_color="#d4ac0d", text_color="#1a1a2e",
            height=42, command=self._generate_codes,
        )
        self.gen_btn.pack(fill="x", padx=15, pady=5)

        btn_row = ctk.CTkFrame(control_frame, fg_color="transparent")
        btn_row.pack(fill="x", padx=15, pady=5)

        self.check_btn = ctk.CTkButton(
            btn_row, text="CHECK", font=("Segoe UI", 13, "bold"),
            fg_color="#2ecc71", hover_color="#27ae60", text_color="white",
            height=42, command=self._start_checking,
        )
        self.check_btn.pack(side="left", expand=True, fill="x", padx=(0, 5))

        self.stop_btn = ctk.CTkButton(
            btn_row, text="STOP", font=("Segoe UI", 13, "bold"),
            fg_color="#e74c3c", hover_color="#c0392b", text_color="white",
            height=42, state="disabled", command=self._stop_checking,
        )
        self.stop_btn.pack(side="left", expand=True, fill="x", padx=(5, 0))

        settings_frame = ctk.CTkFrame(control_frame, fg_color="transparent")
        settings_frame.pack(fill="x", padx=15, pady=(5, 15))

        ctk.CTkLabel(
            settings_frame, text="Codes:", font=("Segoe UI", 11),
            text_color="#888888",
        ).pack(side="left")

        self.count_entry = ctk.CTkEntry(
            settings_frame, width=70, font=("Segoe UI", 12),
            fg_color="#0f3460", border_color="#1a1a2e",
        )
        self.count_entry.pack(side="left", padx=5)
        self.count_entry.insert(0, "50")

        ctk.CTkLabel(
            settings_frame, text="Threads:", font=("Segoe UI", 11),
            text_color="#888888",
        ).pack(side="left", padx=(10, 0))

        self.thread_entry = ctk.CTkEntry(
            settings_frame, width=50, font=("Segoe UI", 12),
            fg_color="#0f3460", border_color="#1a1a2e",
        )
        self.thread_entry.pack(side="left", padx=5)
        self.thread_entry.insert(0, "15")

    def _build_right_panel(self, parent: ctk.CTkFrame) -> None:
        progress_frame = ctk.CTkFrame(parent, fg_color="#16213e", corner_radius=12)
        progress_frame.pack(fill="x", pady=(0, 10))

        ctk.CTkLabel(
            progress_frame, text="Checking Progress",
            font=("Segoe UI", 14, "bold"), text_color="#e0e0e0",
        ).pack(padx=15, pady=(15, 5), anchor="w")

        progress_row = ctk.CTkFrame(progress_frame, fg_color="transparent")
        progress_row.pack(fill="x", padx=15, pady=(0, 15))

        self.progress_bar = ctk.CTkProgressBar(
            progress_row, height=22, corner_radius=6,
            fg_color="#0f3460", progress_color="#3498db",
        )
        self.progress_bar.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.progress_bar.set(0)

        self.progress_pct = ctk.CTkLabel(
            progress_row, text="0.0%", font=("Segoe UI", 14, "bold"),
            text_color="#3498db",
        )
        self.progress_pct.pack(side="right")

        log_frame = ctk.CTkFrame(parent, fg_color="#16213e", corner_radius=12)
        log_frame.pack(fill="both", expand=True)

        log_header = ctk.CTkFrame(log_frame, fg_color="transparent")
        log_header.pack(fill="x", padx=15, pady=(15, 5))

        ctk.CTkLabel(
            log_header, text="Live Results & Activity Log",
            font=("Segoe UI", 14, "bold"), text_color="#e0e0e0",
        ).pack(side="left")

        self.export_btn = ctk.CTkButton(
            log_header, text="Export", font=("Segoe UI", 11, "bold"),
            fg_color="#e74c3c", hover_color="#c0392b", width=80, height=30,
            command=self._export_valid_codes,
        )
        self.export_btn.pack(side="right", padx=(5, 0))

        self.clear_btn = ctk.CTkButton(
            log_header, text="Clear", font=("Segoe UI", 11),
            fg_color="transparent", hover_color="#2a2a4a", width=60, height=30,
            text_color="#888888", command=self._clear_log,
        )
        self.clear_btn.pack(side="right")

        self.log_text = ctk.CTkTextbox(
            log_frame, font=("Consolas", 11),
            fg_color="#0a0a1a", text_color="#00ff00",
            corner_radius=8, state="disabled",
        )
        self.log_text.pack(fill="both", expand=True, padx=15, pady=(5, 15))

    def _add_log(self, message: str) -> None:
        def _update() -> None:
            self.log_text.configure(state="normal")
            self.log_text.insert("end", format_log_entry(message) + "\n")
            self.log_text.see("end")
            self.log_text.configure(state="disabled")

        self.after(0, _update)

    def _update_status(self, text: str) -> None:
        self.status_label.configure(text=text)

    def _load_codes_file(self) -> None:
        filepath = filedialog.askopenfilename(
            title="Select Codes File",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
        )
        if filepath:
            try:
                self._codes = load_codes_from_file(filepath)
                filename = os.path.basename(filepath)
                self.loaded_label.configure(
                    text=f"{len(self._codes)} codes loaded"
                )
                self._add_log(
                    f"Loaded {len(self._codes)} codes from {filename}"
                )
                self._update_status(f"Loaded {len(self._codes)} codes")
            except Exception as e:
                self._add_log(f"Error loading file: {e}")

    def _generate_codes(self) -> None:
        try:
            count = int(self.count_entry.get())
        except ValueError:
            count = 50

        codes = generate_codes(count)
        filepath = save_codes_to_file(codes)
        self._codes = codes
        self._generated_count += count

        self.loaded_label.configure(text=f"{len(codes)} codes loaded")
        self._add_log(f"Generated {count} codes and saved to {filepath}")
        self._update_status(f"Generated {count} codes")

        self.stats_bar.update_stats(
            valid=self._checker.stats.valid,
            invalid=self._checker.stats.invalid,
            generated=self._generated_count,
            checked=self._checker.stats.checked,
            progress=self._checker.stats.progress,
        )

    def _test_single_code(self) -> None:
        code = self.single_entry.get().strip()
        if not code:
            self._add_log("Please enter a code to test")
            return

        self.test_btn.configure(state="disabled", text="Testing...")
        self._add_log(f"Testing single code: {code}")

        def _run() -> None:
            result = self._checker.check_single(code)
            self.after(0, lambda: self._on_single_result(result))

        threading.Thread(target=_run, daemon=True).start()

    def _on_single_result(self, result: CheckResult) -> None:
        self.test_btn.configure(state="normal", text="Test Code")
        if result.valid:
            self._add_log(f"VALID CODE FOUND: {result.gift_url}")
            self._valid_codes.append(result.code)
        else:
            self._add_log(f"Invalid code (status: {result.status_code})")

    def _start_checking(self) -> None:
        if not self._codes:
            self._add_log("No codes loaded. Generate or load codes first.")
            return

        try:
            max_threads = int(self.thread_entry.get())
        except ValueError:
            max_threads = 15

        self._checker.max_threads = max_threads
        self._valid_codes = []

        self.check_btn.configure(state="disabled")
        self.stop_btn.configure(state="normal")
        self.gen_btn.configure(state="disabled")
        self.load_btn.configure(state="disabled")

        self.progress_bar.set(0)
        self.progress_pct.configure(text="0.0%")

        def _run() -> None:
            self._checker.check_codes(self._codes)
            self.after(0, self._on_checking_complete)

        threading.Thread(target=_run, daemon=True).start()

    def _on_check_result(self, result: CheckResult) -> None:
        if result.valid:
            self._valid_codes.append(result.code)
            self._add_log(f"VALID CODE FOUND: {result.gift_url}")
            self._add_log("Valid code saved to valid_codes.txt")
        else:
            count = self._checker.stats.invalid
            if count % 10 == 0 and count > 0:
                self._add_log(f"Invalid codes: {count}")

    def _on_check_progress(self, stats: CheckerStats) -> None:
        def _update() -> None:
            progress = stats.progress / 100
            self.progress_bar.set(progress)
            self.progress_pct.configure(text=f"{stats.progress:.1f}%")
            self.stats_bar.update_stats(
                valid=stats.valid,
                invalid=stats.invalid,
                generated=self._generated_count,
                checked=stats.checked,
                progress=stats.progress,
            )

        self.after(0, _update)

    def _on_checking_complete(self) -> None:
        self.check_btn.configure(state="normal")
        self.stop_btn.configure(state="disabled")
        self.gen_btn.configure(state="normal")
        self.load_btn.configure(state="normal")

        stats = self._checker.stats
        self._add_log(
            f"Checking completed! Valid: {stats.valid}, Invalid: {stats.invalid}"
        )
        self._update_status("Checking complete")

        if self._valid_codes:
            filepath = save_valid_codes(self._valid_codes)
            self._add_log(f"Valid codes exported to {filepath}")

    def _stop_checking(self) -> None:
        self._checker.stop()
        self.stop_btn.configure(state="disabled")
        self._add_log("Stop requested...")
        self._update_status("Stopping...")

    def _export_valid_codes(self) -> None:
        if not self._valid_codes:
            self._add_log("No valid codes to export")
            return
        filepath = save_valid_codes(self._valid_codes)
        self._add_log(f"Exported {len(self._valid_codes)} valid codes to {filepath}")

    def _clear_log(self) -> None:
        self.log_text.configure(state="normal")
        self.log_text.delete("1.0", "end")
        self.log_text.configure(state="disabled")


def run_app() -> None:
    app = NitroCheckerApp()
    app.mainloop()
