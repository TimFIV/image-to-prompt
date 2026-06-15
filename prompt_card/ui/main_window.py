import os
from datetime import datetime
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QPushButton, QSplitter, QMessageBox, QStatusBar,
    QListWidget, QListWidgetItem, QLabel, QFrame,
    QProgressBar
)
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtGui import QFont, QPixmap, QIcon, QColor
from prompt_card.config import AppConfig
from prompt_card.history import HistoryEntry, add_entry, get_history, update_entry, delete_entry
from prompt_card.ui.config_dialog import ConfigDialog
from prompt_card.ui.image_drop import ImageDropZone
from prompt_card.ui.prompt_panel import PromptResultPanel
from prompt_card.ui.styles import DARK_THEME, STATUS_COLORS
from prompt_card.api_worker import ApiWorker

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.config = AppConfig.load()
        self.worker = None
        self.current_entry_id = None
        self._loading_history = False
        self.setWindowTitle("Image-to-Prompt Tool")
        self.setMinimumSize(1000, 650)
        self.setStyleSheet(DARK_THEME)
        self._init_ui()
        self._load_history()
        self._check_config()
        self._setup_shortcuts()

    def _init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(12, 12, 12, 12)
        main_layout.setSpacing(12)

        header = QHBoxLayout()
        header.setSpacing(12)

        logo = QLabel("Image-to-Prompt")
        logo.setStyleSheet("font-size: 20px; font-weight: bold; color: #7aa2f7; background: transparent;")
        header.addWidget(logo)

        subtitle = QLabel("AI-powered prompt generation")
        subtitle.setStyleSheet("color: #565f89; font-size: 12px; background: transparent; padding-top: 4px;")
        header.addWidget(subtitle)

        header.addStretch()

        self.cancel_btn = QPushButton("  Cancel  ")
        self.cancel_btn.setObjectName("cancelBtn")
        self.cancel_btn.hide()
        self.cancel_btn.clicked.connect(self._cancel_analysis)
        header.addWidget(self.cancel_btn)

        settings_btn = QPushButton("  Settings  ")
        settings_btn.clicked.connect(self._open_settings)
        header.addWidget(settings_btn)

        main_layout.addLayout(header)

        sep = QFrame()
        sep.setObjectName("separator")
        sep.setFrameShape(QFrame.HLine)
        main_layout.addWidget(sep)

        splitter = QSplitter(Qt.Horizontal)
        splitter.setStyleSheet("QSplitter { background: transparent; }")

        left_panel = QWidget()
        left_panel.setStyleSheet("background: transparent;")
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 4, 0)
        left_layout.setSpacing(8)

        self.image_drop = ImageDropZone()
        self.image_drop.image_selected.connect(self._on_image_selected)
        left_layout.addWidget(self.image_drop, stretch=3)

        history_header = QHBoxLayout()
        history_label = QLabel("History")
        history_label.setStyleSheet("color: #7aa2f7; font-weight: 600; font-size: 13px; background: transparent;")
        history_header.addWidget(history_label)
        history_header.addStretch()

        clear_history_btn = QPushButton("Clear")
        clear_history_btn.setObjectName("dangerBtn")
        clear_history_btn.setFixedHeight(26)
        clear_history_btn.clicked.connect(self._clear_history)
        history_header.addWidget(clear_history_btn)

        left_layout.addLayout(history_header)

        self.history_list = QListWidget()
        self.history_list.setIconSize(QSize(32, 32))
        self.history_list.setSpacing(2)
        self.history_list.itemClicked.connect(self._on_history_clicked)
        self.history_list.itemDoubleClicked.connect(self._on_history_double_clicked)
        left_layout.addWidget(self.history_list, stretch=1)

        splitter.addWidget(left_panel)

        self.prompt_panel = PromptResultPanel()
        self.prompt_panel.copy_requested.connect(self._copy_text)
        splitter.addWidget(self.prompt_panel)

        splitter.setSizes([380, 620])
        main_layout.addWidget(splitter, stretch=1)

        progress_row = QHBoxLayout()
        progress_row.setSpacing(8)

        self.progress_label = QLabel("Ready")
        self.progress_label.setStyleSheet("color: #787c99; font-size: 11px; background: transparent;")
        self.progress_label.setFixedWidth(100)
        progress_row.addWidget(self.progress_label)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.hide()
        progress_row.addWidget(self.progress_bar, stretch=1)

        main_layout.addLayout(progress_row)

        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready")

    def _setup_shortcuts(self):
        from PyQt5.QtWidgets import QShortcut
        from PyQt5.QtGui import QKeySequence

        paste_shortcut = QShortcut(QKeySequence.Paste, self)
        paste_shortcut.activated.connect(self._paste_image)

    def _paste_image(self):
        from PyQt5.QtWidgets import QApplication
        clipboard = QApplication.clipboard()
        pixmap = clipboard.pixmap()
        if pixmap and not pixmap.isNull():
            import tempfile
            path = os.path.join(tempfile.gettempdir(), "clipboard_image.png")
            pixmap.save(path, "PNG")
            self.image_drop._set_image(path)

    def _check_config(self):
        if not self.config.base_url or not self.config.api_key or not self.config.model:
            self._open_settings()

    def _open_settings(self):
        dialog = ConfigDialog(self.config, self)
        if dialog.exec_():
            self.config = AppConfig.load()
            self.status_bar.showMessage("Settings saved")

    def _on_image_selected(self, image_path: str):
        if self._loading_history:
            return
        if self.worker and self.worker.isRunning():
            self.worker.terminate()

        entry = HistoryEntry(image_path=image_path, title=image_path.split("/")[-1].split("\\")[-1])
        add_entry(entry)
        self.current_entry_id = entry.id
        self._load_history()

        self._start_analysis(image_path, entry.title)

    def _start_analysis(self, image_path: str, title: str):
        self.prompt_panel.set_status("Analyzing...", STATUS_COLORS["running"])
        self.progress_bar.setValue(0)
        self.progress_bar.show()
        self.progress_label.setText("Starting...")
        self.progress_label.setStyleSheet("color: #e0af68; font-size: 11px; background: transparent;")
        self.cancel_btn.show()
        self.status_bar.showMessage(f"Analyzing: {title}")

        self.worker = ApiWorker(image_path, self.config)
        self.worker.progress.connect(self._on_progress)
        self.worker.phase_changed.connect(self._on_phase_changed)
        self.worker.finished.connect(self._on_analysis_done)
        self.worker.error.connect(self._on_analysis_error)
        self.worker.start()

    def _cancel_analysis(self):
        if self.worker and self.worker.isRunning():
            self.worker.terminate()
            self.worker.wait(1000)
        self.progress_bar.hide()
        self.cancel_btn.hide()
        self.progress_label.setText("Canceled")
        self.progress_label.setStyleSheet("color: #e0af68; font-size: 11px; background: transparent;")
        self.prompt_panel.set_status("Analysis canceled", STATUS_COLORS["running"])
        self.status_bar.showMessage("Analysis canceled")
        if self.current_entry_id:
            update_entry(self.current_entry_id, {"status": "failed", "error": "Canceled by user"})
            self._load_history()

    def _on_progress(self, msg: str, value: int):
        self.progress_bar.setValue(value)
        self.status_bar.showMessage(msg)

    def _on_phase_changed(self, phase: str):
        phase_labels = {
            "preparing": "Preparing...",
            "calling_api": "Calling API...",
            "parsing": "Parsing...",
            "done": "Done",
        }
        self.progress_label.setText(phase_labels.get(phase, phase))

    def _on_analysis_done(self, result: dict):
        self.progress_bar.setValue(100)
        self.progress_label.setText("Done")
        self.progress_label.setStyleSheet("color: #9ece6a; font-size: 11px; background: transparent;")
        self.cancel_btn.hide()
        self.prompt_panel.show_result(result)
        self.status_bar.showMessage("Analysis complete")
        if self.current_entry_id:
            update_entry(self.current_entry_id, {"analysis": result, "status": "success"})
            self._load_history()

    def _on_analysis_error(self, error: str):
        self.progress_bar.hide()
        self.cancel_btn.hide()
        self.progress_label.setText("Error")
        self.progress_label.setStyleSheet("color: #f7768e; font-size: 11px; background: transparent;")
        self.prompt_panel.set_status(f"Error: {error}", STATUS_COLORS["failed"])
        self.status_bar.showMessage(f"Error: {error}")
        if self.current_entry_id:
            update_entry(self.current_entry_id, {"status": "failed", "error": error})
            self._load_history()

    def _load_history(self):
        self.history_list.clear()
        entries = get_history()
        for entry in entries:
            status = entry.get("status", "")
            status_icon = {"success": "✓", "failed": "✗", "running": "…"}.get(status, "?")
            status_color = STATUS_COLORS.get(status, "#787c99")
            title = entry.get("title", "Unknown")
            created = entry.get("created_at", "")
            time_str = ""
            if created:
                try:
                    dt = datetime.fromisoformat(created)
                    time_str = dt.strftime("%m-%d %H:%M")
                except (ValueError, TypeError):
                    pass
            display = f"{status_icon}  {title}"
            if time_str:
                display += f"  ({time_str})"

            item = QListWidgetItem(display)
            item.setData(Qt.UserRole, entry.get("id"))
            item.setForeground(QColor(status_color))

            thumb_path = entry.get("thumbnail_path") or entry.get("image_path", "")
            if thumb_path and os.path.isfile(thumb_path):
                pixmap = QPixmap(thumb_path)
                if not pixmap.isNull():
                    icon = QIcon(pixmap.scaled(32, 32, Qt.KeepAspectRatio, Qt.SmoothTransformation))
                    item.setIcon(icon)

            self.history_list.addItem(item)

    def _on_history_clicked(self, item: QListWidgetItem):
        entry_id = item.data(Qt.UserRole)
        entries = get_history()
        entry = next((e for e in entries if e.get("id") == entry_id), None)
        if not entry:
            return
        self.current_entry_id = entry_id
        image_path = entry.get("image_path", "")
        if image_path:
            self._loading_history = True
            self.image_drop._set_image(image_path)
            self._loading_history = False
        if entry.get("analysis"):
            self.prompt_panel.show_result(entry["analysis"])
            self.status_bar.showMessage(f"Viewing: {entry.get('title', '')}")
        else:
            self.prompt_panel.set_status(f"No result ({entry.get('status', 'unknown')})", STATUS_COLORS["running"])
            self.prompt_panel.clear()
            self.status_bar.showMessage(f"No analysis for: {entry.get('title', '')}")

    def _on_history_double_clicked(self, item: QListWidgetItem):
        entry_id = item.data(Qt.UserRole)
        entries = get_history()
        entry = next((e for e in entries if e.get("id") == entry_id), None)
        if not entry:
            return
        if entry.get("status") == "failed" and entry.get("image_path"):
            self.current_entry_id = entry_id
            self._loading_history = True
            self.image_drop._set_image(entry["image_path"])
            self._loading_history = False
            self._start_analysis(entry["image_path"], entry.get("title", ""))

    def _clear_history(self):
        from prompt_card.history import clear_history
        clear_history()
        self.history_list.clear()
        self.prompt_panel.clear()
        self.status_bar.showMessage("History cleared")

    def _copy_text(self, text: str, label: str):
        from PyQt5.QtWidgets import QApplication
        clipboard = QApplication.clipboard()
        clipboard.setText(text)
        self.status_bar.showMessage(f"Copied: {label}", 2000)
