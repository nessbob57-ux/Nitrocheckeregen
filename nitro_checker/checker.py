import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
from typing import Callable

import requests


GIFT_API_URL = "https://discord.com/api/v9/entitlements/gift-codes/{code}?with_application=false&with_subscription_plan=true"

REQUEST_TIMEOUT = 10


@dataclass
class CheckResult:
    code: str
    valid: bool
    status_code: int
    gift_url: str = ""


@dataclass
class CheckerStats:
    total: int = 0
    checked: int = 0
    valid: int = 0
    invalid: int = 0

    @property
    def progress(self) -> float:
        if self.total == 0:
            return 0.0
        return (self.checked / self.total) * 100


class NitroChecker:
    def __init__(
        self,
        max_threads: int = 10,
        on_result: Callable[[CheckResult], None] | None = None,
        on_progress: Callable[[CheckerStats], None] | None = None,
        on_log: Callable[[str], None] | None = None,
    ):
        self.max_threads = max_threads
        self.on_result = on_result
        self.on_progress = on_progress
        self.on_log = on_log
        self.stats = CheckerStats()
        self._stop_event = threading.Event()
        self._lock = threading.Lock()
        self._running = False

    def _log(self, message: str) -> None:
        if self.on_log:
            self.on_log(message)

    def check_single(self, code: str) -> CheckResult:
        url = GIFT_API_URL.format(code=code)
        try:
            response = requests.get(url, timeout=REQUEST_TIMEOUT)
            if response.status_code == 200:
                gift_url = f"discord.gift/{code}"
                return CheckResult(
                    code=code, valid=True, status_code=200, gift_url=gift_url
                )
            return CheckResult(
                code=code, valid=False, status_code=response.status_code
            )
        except requests.RequestException:
            return CheckResult(code=code, valid=False, status_code=0)

    def _worker(self, code: str) -> CheckResult | None:
        if self._stop_event.is_set():
            return None
        result = self.check_single(code)
        with self._lock:
            self.stats.checked += 1
            if result.valid:
                self.stats.valid += 1
            else:
                self.stats.invalid += 1
        if self.on_result:
            self.on_result(result)
        if self.on_progress:
            self.on_progress(self.stats)
        return result

    def suggest_thread_count(self, code_count: int) -> int:
        if code_count <= 10:
            return min(code_count, 5)
        if code_count <= 50:
            return min(code_count, 10)
        if code_count <= 200:
            return min(code_count, 20)
        return min(code_count, self.max_threads)

    def check_codes(self, codes: list[str]) -> list[CheckResult]:
        self._stop_event.clear()
        self._running = True
        self.stats = CheckerStats(total=len(codes))

        thread_count = self.suggest_thread_count(len(codes))
        self._log(f"Suggested thread count for {len(codes)} codes: {thread_count}")
        self._log("Starting code checking with performance optimization...")
        self._log("Mode: NO PROXY")
        self._log(f"Total codes to check: {len(codes)}")
        self._log(f"Using {thread_count} threads (optimized)")
        self._log(f"Starting {thread_count} optimized worker threads...")

        results: list[CheckResult] = []

        with ThreadPoolExecutor(max_workers=thread_count) as executor:
            futures = {
                executor.submit(self._worker, code): code for code in codes
            }
            for future in as_completed(futures):
                if self._stop_event.is_set():
                    break
                result = future.result()
                if result is not None:
                    results.append(result)

        self._running = False
        return results

    def stop(self) -> None:
        self._stop_event.set()
        self._log("Checking stopped by user")

    @property
    def is_running(self) -> bool:
        return self._running
