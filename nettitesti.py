import os
import socket
import statistics
import tempfile
import threading
import time
import urllib.request
import customtkinter as ctk

HOST = "speed.cloudflare.com"
PORT = 443
DOWNLOAD_URL = f"https://{HOST}/__down?bytes=25000000"
UPLOAD_URL = f"https://{HOST}/__up"
TRANSFER_BYTES = 25_000_000
PING_SAMPLES = 5


class SpeedTestApp(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Netin nopeustesti")
        self.geometry("460x340")
        self.resizable(False, False)
        ctk.set_appearance_mode("dark")

        self.lbl_title = ctk.CTkLabel(
            self,
            text="Ping-, lataus- ja lähetystesti (25 MB)",
            font=ctk.CTkFont(size=18, weight="bold"),
        )
        self.lbl_title.pack(pady=(16, 4))

        self.lbl_status = ctk.CTkLabel(self, text="Valmis", text_color="#94a3b8")
        self.lbl_status.pack(pady=(0, 8))

        self.lbl_ping = ctk.CTkLabel(
            self,
            text="Ping: -- ms",
            font=ctk.CTkFont(size=16, weight="bold"),
        )
        self.lbl_ping.pack(pady=(0, 6))

        self.lbl_down = ctk.CTkLabel(
            self,
            text="Lataus: -- Mbps  (-- MB/s)",
            font=ctk.CTkFont(size=16, weight="bold"),
        )
        self.lbl_down.pack(pady=(0, 6))

        self.lbl_up = ctk.CTkLabel(
            self,
            text="Lähetys: -- Mbps  (-- MB/s)",
            font=ctk.CTkFont(size=16, weight="bold"),
        )
        self.lbl_up.pack(pady=(0, 8))

        self.lbl_details = ctk.CTkLabel(
            self, text="Kesto: lataus -- s  |  lähetys -- s", text_color="#cbd5e1"
        )
        self.lbl_details.pack(pady=(0, 14))

        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack()

        self.btn_all = ctk.CTkButton(
            btn_frame, text="Kaikki", command=lambda: self.start_test("all"), width=95
        )
        self.btn_all.grid(row=0, column=0, padx=4)

        self.btn_ping = ctk.CTkButton(
            btn_frame, text="Ping", command=lambda: self.start_test("ping"), width=95
        )
        self.btn_ping.grid(row=0, column=1, padx=4)

        self.btn_down = ctk.CTkButton(
            btn_frame, text="Lataus", command=lambda: self.start_test("down"), width=95
        )
        self.btn_down.grid(row=0, column=2, padx=4)

        self.btn_up = ctk.CTkButton(
            btn_frame, text="Lähetys", command=lambda: self.start_test("up"), width=95
        )
        self.btn_up.grid(row=0, column=3, padx=4)

    def _set_buttons_enabled(self, enabled: bool) -> None:
        state = "normal" if enabled else "disabled"
        self.btn_all.configure(state=state)
        self.btn_ping.configure(state=state)
        self.btn_down.configure(state=state)
        self.btn_up.configure(state=state)

    def start_test(self, mode: str) -> None:
        self._set_buttons_enabled(False)
        self.lbl_status.configure(text="Testi käynnissä...")
        threading.Thread(target=self._run_tests, args=(mode,), daemon=True).start()

    def _measure_ping(self, samples: int = PING_SAMPLES) -> float:
        times_ms: list[float] = []
        for _ in range(samples):
            start = time.perf_counter()
            with socket.create_connection((HOST, PORT), timeout=5):
                pass
            times_ms.append((time.perf_counter() - start) * 1000)
        return statistics.median(times_ms)

    def _measure_download(self) -> tuple[float, float]:
        tmp_path = os.path.join(tempfile.gettempdir(), "hakola_speedtest.tmp")
        try:
            start = time.perf_counter()
            req = urllib.request.Request(DOWNLOAD_URL, headers={"User-Agent": "Mozilla/5.0"})
            total_read = 0

            with urllib.request.urlopen(req, timeout=30) as resp, open(tmp_path, "wb") as out:
                while True:
                    chunk = resp.read(262144)
                    if not chunk:
                        break
                    out.write(chunk)
                    total_read += len(chunk)

            elapsed = max(time.perf_counter() - start, 0.001)
            mbps = ((total_read / 1_000_000) * 8) / elapsed
            return mbps, elapsed
        finally:
            if os.path.exists(tmp_path):
                try:
                    os.remove(tmp_path)
                except OSError:
                    pass

    def _measure_upload(self) -> tuple[float, float]:
        payload = os.urandom(TRANSFER_BYTES)
        start = time.perf_counter()
        req = urllib.request.Request(
            UPLOAD_URL,
            data=payload,
            method="POST",
            headers={
                "User-Agent": "Mozilla/5.0",
                "Content-Type": "application/octet-stream",
                "Content-Length": str(len(payload)),
            },
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            resp.read()

        elapsed = max(time.perf_counter() - start, 0.001)
        mbps = ((len(payload) / 1_000_000) * 8) / elapsed
        return mbps, elapsed

    def _run_tests(self, mode: str) -> None:
        ping_text = None
        down_text = None
        up_text = None
        down_sec = "--"
        up_sec = "--"

        try:
            if mode in ("all", "ping"):
                self.after(0, lambda: self.lbl_status.configure(text="Mitataan pingiä..."))
                ping_ms = self._measure_ping()
                ping_text = f"Ping: {ping_ms:.1f} ms"

            if mode in ("all", "down"):
                self.after(0, lambda: self.lbl_status.configure(text="Mitataan latausnopeutta..."))
                d_mbps, d_elapsed = self._measure_download()
                down_sec = f"{d_elapsed:.2f} s"
                down_text = f"Lataus: {d_mbps:.2f} Mbps  ({d_mbps / 8:.2f} MB/s)"

            if mode in ("all", "up"):
                self.after(0, lambda: self.lbl_status.configure(text="Mitataan lähetysnopeutta..."))
                u_mbps, u_elapsed = self._measure_upload()
                up_sec = f"{u_elapsed:.2f} s"
                up_text = f"Lähetys: {u_mbps:.2f} Mbps  ({u_mbps / 8:.2f} MB/s)"

            detail_text = f"Kesto: lataus {down_sec}  |  lähetys {up_sec}"
            self.after(
                0,
                lambda: self._apply_results(ping_text, down_text, up_text, detail_text, "Valmis"),
            )
        except Exception as exc:
            err_msg = str(exc) or "Tuntematon virhe"
            self.after(
                0,
                lambda: self._apply_results(None, None, None, f"Virhe: {err_msg}", "Epäonnistui"),
            )

    def _apply_results(
        self,
        ping_text: str | None,
        down_text: str | None,
        up_text: str | None,
        detail_text: str,
        status_text: str,
    ) -> None:
        if ping_text is not None:
            self.lbl_ping.configure(text=ping_text)
        if down_text is not None:
            self.lbl_down.configure(text=down_text)
        if up_text is not None:
            self.lbl_up.configure(text=up_text)
        self.lbl_details.configure(text=detail_text)
        self.lbl_status.configure(text=status_text)
        self._set_buttons_enabled(True)


if __name__ == "__main__":
    app = SpeedTestApp()
    app.mainloop()