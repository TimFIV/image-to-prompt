DARK_THEME = """
QMainWindow, QDialog {
    background-color: #1a1b26;
    color: #c0caf5;
}

QWidget {
    background-color: #1a1b26;
    color: #c0caf5;
    font-family: "Segoe UI", "Microsoft YaHei", sans-serif;
    font-size: 13px;
}

QLabel {
    color: #c0caf5;
    background: transparent;
}

QPushButton {
    background-color: #2f3354;
    color: #c0caf5;
    border: 1px solid #3b3f5c;
    border-radius: 6px;
    padding: 6px 16px;
    font-weight: 500;
}
QPushButton:hover {
    background-color: #3d4168;
    border-color: #7aa2f7;
}
QPushButton:pressed {
    background-color: #1e2040;
}
QPushButton:disabled {
    background-color: #1f2335;
    color: #565f89;
    border-color: #2f3354;
}
QPushButton#primaryBtn {
    background-color: #7aa2f7;
    color: #1a1b26;
    border: none;
    font-weight: 600;
}
QPushButton#primaryBtn:hover {
    background-color: #89b4fa;
}
QPushButton#dangerBtn {
    background-color: transparent;
    color: #f7768e;
    border: 1px solid #f7768e;
}
QPushButton#dangerBtn:hover {
    background-color: #f7768e20;
}
QPushButton#cancelBtn {
    background-color: transparent;
    color: #e0af68;
    border: 1px solid #e0af68;
}
QPushButton#cancelBtn:hover {
    background-color: #e0af6820;
}

QLineEdit {
    background-color: #24283b;
    color: #c0caf5;
    border: 1px solid #3b3f5c;
    border-radius: 6px;
    padding: 8px 12px;
    font-size: 13px;
    selection-background-color: #7aa2f740;
}
QLineEdit:focus {
    border-color: #7aa2f7;
}

QTextEdit {
    background-color: #1f2335;
    color: #c0caf5;
    border: 1px solid #3b3f5c;
    border-radius: 8px;
    padding: 12px;
    font-family: "Cascadia Code", "Consolas", monospace;
    font-size: 12px;
    line-height: 1.5;
}
QTextEdit:focus {
    border-color: #7aa2f7;
}

QTabWidget::pane {
    border: 1px solid #3b3f5c;
    border-radius: 8px;
    background-color: #1f2335;
    top: -1px;
}
QTabBar::tab {
    background-color: #24283b;
    color: #787c99;
    border: 1px solid #3b3f5c;
    border-bottom: none;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    padding: 8px 18px;
    margin-right: 2px;
    font-weight: 500;
}
QTabBar::tab:selected {
    background-color: #1f2335;
    color: #7aa2f7;
    border-color: #3b3f5c;
    font-weight: 600;
}
QTabBar::tab:hover:!selected {
    background-color: #2f3354;
    color: #c0caf5;
}

QListWidget {
    background-color: #24283b;
    color: #c0caf5;
    border: 1px solid #3b3f5c;
    border-radius: 8px;
    padding: 4px;
    outline: none;
}
QListWidget::item {
    padding: 8px 12px;
    border-radius: 4px;
    margin: 1px 2px;
}
QListWidget::item:selected {
    background-color: #7aa2f730;
    color: #7aa2f7;
}
QListWidget::item:hover:!selected {
    background-color: #2f3354;
}

QSplitter::handle {
    background-color: #3b3f5c;
    width: 2px;
    margin: 8px 4px;
}
QSplitter::handle:hover {
    background-color: #7aa2f7;
}

QStatusBar {
    background-color: #16161e;
    color: #787c99;
    border-top: 1px solid #3b3f5c;
    font-size: 12px;
    padding: 4px 8px;
}

QScrollBar:vertical {
    background-color: #1a1b26;
    width: 10px;
    border-radius: 5px;
    margin: 0;
}
QScrollBar::handle:vertical {
    background-color: #3b3f5c;
    border-radius: 5px;
    min-height: 30px;
}
QScrollBar::handle:vertical:hover {
    background-color: #7aa2f7;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
    background: none;
}

QScrollBar:horizontal {
    background-color: #1a1b26;
    height: 10px;
    border-radius: 5px;
}
QScrollBar::handle:horizontal {
    background-color: #3b3f5c;
    border-radius: 5px;
    min-width: 30px;
}
QScrollBar::handle:horizontal:hover {
    background-color: #7aa2f7;
}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0px;
}

QMessageBox {
    background-color: #1a1b26;
}
QMessageBox QLabel {
    color: #c0caf5;
}

QToolTip {
    background-color: #2f3354;
    color: #c0caf5;
    border: 1px solid #7aa2f7;
    border-radius: 4px;
    padding: 6px 10px;
    font-size: 12px;
}

QProgressBar {
    background-color: #24283b;
    border: 1px solid #3b3f5c;
    border-radius: 6px;
    text-align: center;
    color: #c0caf5;
    font-size: 11px;
    min-height: 8px;
    max-height: 8px;
}
QProgressBar::chunk {
    background-color: #7aa2f7;
    border-radius: 5px;
}

QFrame#separator {
    background-color: #3b3f5c;
    max-height: 1px;
}
"""

STYLE_TAG_COLORS = [
    ("#7aa2f7", "#7aa2f715"),
    ("#9ece6a", "#9ece6a15"),
    ("#e0af68", "#e0af6815"),
    ("#f7768e", "#f7768e15"),
    ("#bb9af7", "#bb9af715"),
    ("#7dcfff", "#7dcfff15"),
]

STATUS_COLORS = {
    "success": "#9ece6a",
    "failed": "#f7768e",
    "running": "#e0af68",
    "ready": "#787c99",
    "info": "#7aa2f7",
}
