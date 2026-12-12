"""PyroGuard automatic monitoring dashboard."""

from __future__ import annotations

import logging
import tkinter as tk
from collections.abc import Callable
from pathlib import Path
from tkinter import filedialog, simpledialog, ttk
from typing import Any

from .alerts import AlertManager
from .config import DetectionConfig
from .core.paths import event_store_path as default_event_store_path
from .core.paths import resource_path
from .detections import Detection
from .engine import DetectionEngine, FrameResult
from .events import EventStore

logger = logging.getLogger(__name__)


class PyroGuardApp(tk.Tk):
    """Single-screen monitoring UI with automatic local source selection."""

    BG = "#08111f"
    PANEL = "#111d31"
    PANEL_2 = "#16243a"
    BORDER = "#263a58"
    TEXT = "#edf4ff"
    MUTED = "#93a8c4"
    BLUE = "#1683ff"
    GREEN = "#1edb72"
    RED = "#ff3b30"
    AMBER = "#ffae3d"

    def __init__(self) -> None:
        super().__init__()
        self.project_root = resource_path()
        self.title("PyroGuard | Automatic Fire & Smoke Monitoring")
        self.geometry("1380x820")
        self.minsize(1050, 680)
        self.configure(bg=self.BG)

        self.config_obj = DetectionConfig(
            model_path=self.project_root / "models" / "fire_smoke.pt",
            audio_path=self.project_root / "mixkit-classic-alarm-995.wav",
            event_store_path=default_event_store_path(),
        )
        if self.config_obj.model_path is None or not self.config_obj.model_path.exists():
            self.config_obj.model_path = None
        if not self.config_obj.audio_path or not self.config_obj.audio_path.exists():
            self.config_obj.audio_path = None
        self.source: str | int | None = self._default_source()
        self.engine: DetectionEngine | None = None
        self.alerts = AlertManager(
            self.config_obj.alert_cooldown_seconds, self.config_obj.audio_path
        )
        self.store = EventStore(self.config_obj.event_store_path)
        self._photo: tk.PhotoImage | None = None
        self._paused = False
        self._auto_started = False
        self.fire_count = 0
        self.smoke_count = 0

        self.status = tk.StringVar(value="Starting automatic monitor")
        self.source_text = tk.StringVar(value=self._source_label())
        self.metrics = tk.StringVar(value="FPS --   |   Latency --")
        self.latest = tk.StringVar(value="No detection yet")
        self.counts = tk.StringVar(value="0 fire   |   0 smoke")
        self.alarm_title = tk.StringVar(value="SYSTEM STARTING")
        self.alarm_detail = tk.StringVar(value="Preparing local AI monitoring")
        self._build_ui()
        self.protocol("WM_DELETE_WINDOW", self.close)
        self.after(350, self._auto_start)

    def _default_source(self) -> str | None:
        video = self.project_root / "Security-Fire.mp4"
        return str(video) if video.exists() else None

    def _source_label(self) -> str:
        if self.source is None:
            return "No automatic video source found"
        return Path(self.source).name if isinstance(self.source, str) else f"Camera {self.source}"

    def _build_ui(self) -> None:
        self._configure_styles()
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)
        shell = tk.Frame(self, bg=self.BG, padx=18, pady=16)
        shell.grid(row=0, column=0, sticky="nsew")
        shell.columnconfigure(0, weight=1)
        shell.rowconfigure(1, weight=1)

        header = tk.Frame(shell, bg=self.BG)
        header.grid(row=0, column=0, sticky="ew", pady=(0, 14))
        header.columnconfigure(1, weight=1)
        tk.Label(
            header, text="PYROGUARD", bg=self.BG, fg=self.TEXT, font=("Segoe UI", 23, "bold")
        ).grid(row=0, column=0, sticky="w")
        tk.Label(
            header,
            text="AUTOMATIC FIRE & SMOKE MONITOR",
            bg=self.BG,
            fg=self.MUTED,
            font=("Segoe UI", 9, "bold"),
        ).grid(row=1, column=0, sticky="w")
        tk.Label(
            header, textvariable=self.source_text, bg=self.BG, fg=self.MUTED, font=("Segoe UI", 10)
        ).grid(row=0, column=1, rowspan=2, padx=28, sticky="w")
        self.auto_badge = tk.Label(
            header,
            text="●  AUTO MONITORING",
            bg="#123528",
            fg=self.GREEN,
            padx=13,
            pady=8,
            font=("Segoe UI", 9, "bold"),
        )
        self.auto_badge.grid(row=0, column=2, rowspan=2, padx=(0, 10))
        self.more_button = self._button(header, "⋮", self.show_menu, self.PANEL_2, width=3)
        self.more_button.grid(row=0, column=3, rowspan=2, sticky="e")

        body = tk.Frame(shell, bg=self.BG)
        body.grid(row=1, column=0, sticky="nsew")
        body.columnconfigure(0, weight=1)
        body.columnconfigure(1, weight=0, minsize=370)
        body.rowconfigure(0, weight=1)
        self._build_video_panel(body)
        self._build_info_panel(body)
        self._build_toolbar(shell)

    def _configure_styles(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(
            "Dark.Treeview",
            background=self.PANEL,
            fieldbackground=self.PANEL,
            foreground=self.TEXT,
            borderwidth=0,
            rowheight=29,
            font=("Segoe UI", 9),
        )
        style.configure(
            "Dark.Treeview.Heading",
            background=self.PANEL_2,
            foreground=self.MUTED,
            relief="flat",
            font=("Segoe UI", 9, "bold"),
        )
        style.map("Dark.Treeview", background=[("selected", "#1e4270")])

    def _card(self, parent: tk.Misc, **kwargs: Any) -> tk.Frame:
        return tk.Frame(
            parent, bg=self.PANEL, highlightbackground=self.BORDER, highlightthickness=1, **kwargs
        )

    def _button(
        self,
        parent: tk.Misc,
        text: str,
        command: Callable[[], object],
        color: str | None = None,
        width: int = 14,
    ) -> tk.Button:
        return tk.Button(
            parent,
            text=text,
            command=command,
            width=width,
            bg=color or self.PANEL_2,
            fg=self.TEXT,
            activebackground=self.BLUE,
            activeforeground="white",
            relief="flat",
            bd=0,
            padx=12,
            pady=9,
            font=("Segoe UI", 10, "bold"),
            cursor="hand2",
        )

    def _build_video_panel(self, parent: tk.Frame) -> None:
        card = self._card(parent)
        card.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        card.columnconfigure(0, weight=1)
        card.rowconfigure(1, weight=1)
        heading = tk.Frame(card, bg=self.PANEL, padx=16, pady=12)
        heading.grid(row=0, column=0, sticky="ew")
        tk.Label(
            heading,
            text="●  LIVE DETECTION",
            bg=self.PANEL,
            fg=self.GREEN,
            font=("Segoe UI", 11, "bold"),
        ).pack(side="left")
        tk.Label(
            heading,
            textvariable=self.metrics,
            bg=self.PANEL,
            fg=self.MUTED,
            font=("Consolas", 10, "bold"),
        ).pack(side="right")
        self.video = tk.Label(
            card,
            text="Waiting for automatic monitor...",
            bg="#050a12",
            fg=self.MUTED,
            anchor="center",
            font=("Segoe UI", 14),
        )
        self.video.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        self.video.bind("<Configure>", lambda _event: self._render_last_frame())
        self._last_result: FrameResult | None = None

    def _build_info_panel(self, parent: tk.Frame) -> None:
        panel = tk.Frame(parent, bg=self.BG)
        panel.grid(row=0, column=1, sticky="nsew")
        panel.rowconfigure(2, weight=1)

        self.alarm_card = tk.Frame(
            panel,
            bg="#3b151a",
            highlightbackground="#8f2730",
            highlightthickness=1,
            padx=16,
            pady=14,
        )
        self.alarm_card.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        self.alarm_card.columnconfigure(1, weight=1)
        self.alarm_icon = tk.Label(
            self.alarm_card,
            text="!",
            bg="#ff3028",
            fg="white",
            width=3,
            height=1,
            font=("Segoe UI", 22, "bold"),
        )
        self.alarm_icon.grid(row=0, column=0, rowspan=2, padx=(0, 12))
        self.alarm_title_label = tk.Label(
            self.alarm_card,
            textvariable=self.alarm_title,
            bg="#3b151a",
            fg="white",
            font=("Segoe UI", 14, "bold"),
            anchor="w",
        )
        self.alarm_title_label.grid(row=0, column=1, sticky="ew")
        self.alarm_detail_label = tk.Label(
            self.alarm_card,
            textvariable=self.alarm_detail,
            bg="#3b151a",
            fg="#ffb7b3",
            font=("Segoe UI", 10),
            anchor="w",
        )
        self.alarm_detail_label.grid(row=1, column=1, sticky="ew")

        info = self._card(panel, padx=15, pady=12)
        info.grid(row=1, column=0, sticky="ew", pady=(0, 12))
        tk.Label(
            info,
            text="DETECTION INFORMATION",
            bg=self.PANEL,
            fg=self.TEXT,
            font=("Segoe UI", 11, "bold"),
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 8))
        self._metric_row(info, 1, "Fire count", self.counts, "fire")
        self._metric_row(info, 2, "Latest detection", self.latest, "time")
        self._metric_row(info, 3, "Source", self.source_text, "source")

        history_card = self._card(panel, padx=10, pady=10)
        history_card.grid(row=2, column=0, sticky="nsew", pady=(0, 12))
        history_card.columnconfigure(0, weight=1)
        history_card.rowconfigure(1, weight=1)
        tk.Label(
            history_card,
            text="EVENT HISTORY",
            bg=self.PANEL,
            fg=self.TEXT,
            font=("Segoe UI", 11, "bold"),
        ).grid(row=0, column=0, sticky="w", padx=5, pady=(0, 6))
        self.history = ttk.Treeview(
            history_card,
            columns=("time", "type", "confidence"),
            show="headings",
            style="Dark.Treeview",
            height=8,
        )
        for column, label, width in (
            ("time", "Time", 68),
            ("type", "Event", 120),
            ("confidence", "Conf.", 60),
        ):
            self.history.heading(column, text=label)
            self.history.column(column, width=width, anchor="w", stretch=column == "type")
        self.history.grid(row=1, column=0, sticky="nsew")

        self.status_card = tk.Frame(
            panel,
            bg="#103322",
            highlightbackground="#1a7146",
            highlightthickness=1,
            padx=14,
            pady=11,
        )
        self.status_card.grid(row=3, column=0, sticky="ew")
        self.status_icon = tk.Label(
            self.status_card,
            text="✓",
            bg=self.GREEN,
            fg="#062516",
            width=3,
            font=("Segoe UI", 17, "bold"),
        )
        self.status_icon.pack(side="left", padx=(0, 10))
        status_text = tk.Frame(self.status_card, bg="#103322")
        status_text.pack(side="left", fill="x", expand=True)
        tk.Label(
            status_text,
            text="SYSTEM STATUS",
            bg="#103322",
            fg=self.GREEN,
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w")
        tk.Label(
            status_text, textvariable=self.status, bg="#103322", fg="#c5f8d9", font=("Segoe UI", 10)
        ).pack(anchor="w")

    def _metric_row(
        self, parent: tk.Frame, row: int, label: str, variable: tk.StringVar, kind: str
    ) -> None:
        color = self.RED if kind == "fire" else self.MUTED
        tk.Label(parent, text=label, bg=self.PANEL, fg=self.MUTED, font=("Segoe UI", 10)).grid(
            row=row, column=0, sticky="w", pady=4
        )
        tk.Label(
            parent,
            textvariable=variable,
            bg=self.PANEL,
            fg=color,
            font=("Segoe UI", 10, "bold"),
            anchor="e",
            wraplength=210,
        ).grid(row=row, column=1, sticky="e", pady=4)

    def _build_toolbar(self, parent: tk.Frame) -> None:
        toolbar = tk.Frame(parent, bg=self.BG)
        toolbar.grid(row=2, column=0, sticky="ew", pady=(14, 0))
        toolbar.columnconfigure(0, weight=1)
        tk.Label(
            toolbar,
            text="AUTO MODE  •  local processing only",
            bg=self.BG,
            fg=self.MUTED,
            font=("Segoe UI", 9),
        ).grid(row=0, column=0, sticky="w")
        self._button(toolbar, "Pause", self.toggle_pause, self.PANEL_2, 10).grid(
            row=0, column=1, padx=4
        )
        self._button(toolbar, "Acknowledge", self.acknowledge, self.PANEL_2, 12).grid(
            row=0, column=2, padx=4
        )
        self._button(toolbar, "Restart", self.restart_auto, self.BLUE, 10).grid(
            row=0, column=3, padx=4
        )

    def _auto_start(self) -> None:
        if self._auto_started:
            return
        self._auto_started = True
        if self.source and self.config_obj.model_path:
            self.start()
        else:
            self._set_alarm("AUTO MODE WAITING", "Add Security-Fire.mp4 and model weights to start")
            self._set_status("Model or video not found", error=True)

    def start(self) -> None:
        if self.engine and self.engine._thread and self.engine._thread.is_alive():
            return
        if self.source is None or self.config_obj.model_path is None:
            self._set_alarm("AUTO MODE WAITING", "Required local source or model is missing")
            self._set_status("Ready - waiting for local files", error=True)
            return
        self.alerts.reset()
        self._paused = False
        self._set_status("Loading model")
        self._set_alarm("SYSTEM STARTING", "Loading local AI model")
        self.engine = DetectionEngine(
            self.config_obj, self._frame, self._event, self._state, self._error
        )
        try:
            self.engine.start(self.source)
        except Exception as exc:  # defensive UI boundary
            self._error(str(exc))

    def restart_auto(self) -> None:
        self.stop()
        self.source = self._default_source()
        self.source_text.set(self._source_label())
        self.after(150, self.start)

    def toggle_pause(self) -> None:
        if not self.engine:
            return
        if self._paused:
            self.engine.resume()
            self._paused = False
        else:
            self.engine.pause()
            self._paused = True

    def acknowledge(self) -> None:
        self.alerts.acknowledge()
        self._set_alarm("ALARM ACKNOWLEDGED", "Monitoring continues without repeated sound")

    def stop(self) -> None:
        self.alerts.acknowledge()
        if self.engine:
            self.engine.stop()
            self.engine = None
        self._paused = False
        self._set_status("Ready")

    def show_menu(self) -> None:
        menu = tk.Menu(
            self,
            tearoff=False,
            bg=self.PANEL_2,
            fg=self.TEXT,
            activebackground=self.BLUE,
            activeforeground="white",
        )
        menu.add_command(label="Open custom video...", command=self.open_video)
        menu.add_command(label="Connect camera / RTSP...", command=self.connect_camera)
        menu.add_command(label="Select model...", command=self.select_model)
        menu.add_separator()
        menu.add_command(label="Return to automatic source", command=self.restart_auto)
        menu.tk_popup(
            self.more_button.winfo_rootx(),
            self.more_button.winfo_rooty() + self.more_button.winfo_height(),
        )

    def open_video(self) -> None:
        value = filedialog.askopenfilename(
            parent=self,
            filetypes=[("Video files", "*.mp4 *.avi *.mkv *.mov"), ("All files", "*.*")],
        )
        if value:
            self.stop()
            self.source = value
            self.source_text.set(self._source_label())
            self.after(150, self.start)

    def connect_camera(self) -> None:
        value = simpledialog.askstring(
            "Camera source", "Camera index or RTSP URL:", parent=self, initialvalue="0"
        )
        if value is None or not value.strip():
            return
        self.stop()
        self.source = int(value) if value.strip().isdigit() else value.strip()
        self.source_text.set(self._source_label())
        self.after(150, self.start)

    def select_model(self) -> None:
        value = filedialog.askopenfilename(
            parent=self, filetypes=[("Model weights", "*.pt *.onnx"), ("All files", "*.*")]
        )
        if value:
            self.stop()
            self.config_obj.model_path = Path(value)
            self.after(150, self.start)

    def _frame(self, result: FrameResult) -> None:
        self._last_result = result
        self.after(0, self._render_last_frame)

    def _render_last_frame(self) -> None:
        result = self._last_result
        if result is None:
            return
        try:
            import cv2

            frame = result.frame.copy()
            for detection in result.detections:
                x1, y1, x2, y2 = detection.bbox
                color = (45, 55, 255) if detection.normalized_class == "fire" else (255, 185, 45)
                cv2.rectangle(frame, (x1, y1), (x2, y2), color, 3)
                label = f"{detection.normalized_class.upper()} {detection.confidence:.0%}"
                cv2.putText(
                    frame, label, (x1, max(28, y1 - 9)), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2
                )
            target_width = max(320, self.video.winfo_width() - 10)
            target_height = max(220, self.video.winfo_height() - 10)
            scale = min(target_width / frame.shape[1], target_height / frame.shape[0])
            if scale < 1:
                frame = cv2.resize(
                    frame,
                    (int(frame.shape[1] * scale), int(frame.shape[0] * scale)),
                    interpolation=cv2.INTER_AREA,
                )
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            _, encoded = cv2.imencode(".ppm", frame)
            self._photo = tk.PhotoImage(data=encoded.tobytes())
            self.video.configure(image=self._photo, text="")
            self.metrics.set(
                f"FPS {result.processing_fps:.1f}   |   "
                f"Latency {result.inference_latency_ms:.0f} ms"
            )
        except Exception as exc:  # keep rendering errors visible without killing worker
            logger.exception("Frame rendering failed")
            self._error(str(exc))

    def _event(self, detection: Detection) -> None:
        self.store.record(detection)
        self.alerts.process(detection)
        if detection.normalized_class == "fire":
            self.fire_count += 1
        if detection.normalized_class == "smoke":
            self.smoke_count += 1
        self.after(0, self._update_event_ui, detection)

    def _update_event_ui(self, detection: Detection) -> None:
        kind = detection.normalized_class
        self.latest.set(f"{kind.upper()}  {detection.confidence:.1%}")
        self.counts.set(f"{self.fire_count} fire   |   {self.smoke_count} smoke")
        if kind == "fire":
            title = "CRITICAL FIRE WARNING" if detection.confidence >= 0.75 else "FIRE DETECTED"
            self._set_alarm(
                title,
                f"Confidence {detection.confidence:.1%}",
                critical=detection.confidence >= 0.75,
            )
            self._set_status(
                "Critical Fire Warning" if detection.confidence >= 0.75 else "Fire Detected"
            )
        else:
            self._set_alarm(
                "SMOKE DETECTED", f"Confidence {detection.confidence:.1%}", critical=False
            )
            self._set_status("Smoke Detected")
        self.history.insert(
            "",
            0,
            values=(
                detection.timestamp.astimezone().strftime("%H:%M:%S"),
                kind.upper(),
                f"{detection.confidence:.1%}",
            ),
        )
        children = self.history.get_children()
        if len(children) > 50:
            self.history.delete(children[-1])

    def _state(self, value: str) -> None:
        self.after(0, lambda: self._set_status(value))

    def _error(self, value: str) -> None:
        logger.error("Application error: %s", value)

        def update_error() -> None:
            self._set_status("Error", error=True)
            self._set_alarm("MODEL / SOURCE ERROR", value)

        self.after(0, update_error)

    def _set_status(self, value: str, error: bool = False) -> None:
        self.status.set(value)
        if error:
            self.status_card.configure(bg="#3b151a", highlightbackground="#8f2730")
            self.status_icon.configure(bg=self.RED, text="!")
        else:
            self.status_card.configure(bg="#103322", highlightbackground="#1a7146")
            self.status_icon.configure(bg=self.GREEN, text="✓")

    def _set_alarm(self, title: str, detail: str, critical: bool = True) -> None:
        self.alarm_title.set(title)
        self.alarm_detail.set(detail)
        if critical and title not in {"SYSTEM STARTING", "SYSTEM NORMAL", "ALARM ACKNOWLEDGED"}:
            bg, border, icon_bg, detail_fg = "#3b151a", "#8f2730", self.RED, "#ffb7b3"
        else:
            bg, border, icon_bg, detail_fg = "#15283b", self.BORDER, self.BLUE, "#b5c9e5"
        self.alarm_card.configure(bg=bg, highlightbackground=border)
        self.alarm_icon.configure(bg=icon_bg)
        for child in self.alarm_card.winfo_children():
            if isinstance(child, tk.Label) and child is not self.alarm_icon:
                child.configure(bg=bg)
        self.alarm_detail_label.configure(fg=detail_fg)

    def close(self) -> None:
        if self.engine:
            self.engine.stop()
        self.destroy()


def main() -> None:
    from .app import main as application_main

    application_main()


if __name__ == "__main__":
    main()
