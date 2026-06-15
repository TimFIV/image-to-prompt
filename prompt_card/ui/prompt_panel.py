import json
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTextEdit,
    QPushButton, QTabWidget, QFrame, QScrollArea
)
from PyQt5.QtCore import pyqtSignal, Qt
from PyQt5.QtGui import QFont
from prompt_card.ui.styles import STYLE_TAG_COLORS

class PromptResultPanel(QWidget):
    copy_requested = pyqtSignal(str, str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        header_row = QHBoxLayout()
        self.status_label = QLabel("Ready")
        self.status_label.setStyleSheet("color: #787c99; font-size: 12px;")
        header_row.addWidget(self.status_label)
        header_row.addStretch()
        layout.addLayout(header_row)

        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        self.tab_zh = self._create_tab("中文")
        self.tab_en = self._create_tab("English")
        self.tab_ja = self._create_tab("日本語")
        self.tab_core = self._create_tab("Core")
        self.tab_recreation = self._create_tab("Recreation")
        self.tab_negative = self._create_tab("Negative")
        self.tab_tags = self._create_tags_tab()
        self.tab_json = self._create_tab("JSON")

        self.tabs.addTab(self.tab_zh["widget"], "中文")
        self.tabs.addTab(self.tab_en["widget"], "English")
        self.tabs.addTab(self.tab_ja["widget"], "日本語")
        self.tabs.addTab(self.tab_core["widget"], "Core")
        self.tabs.addTab(self.tab_recreation["widget"], "Recreation")
        self.tabs.addTab(self.tab_negative["widget"], "Negative")
        self.tabs.addTab(self.tab_tags["widget"], "Tags")
        self.tabs.addTab(self.tab_json["widget"], "JSON")

    def _create_tab(self, name: str) -> dict:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(6)

        top_layout = QHBoxLayout()

        lang_label = QLabel(name)
        lang_label.setStyleSheet("color: #7aa2f7; font-weight: 600; font-size: 13px;")
        top_layout.addWidget(lang_label)
        top_layout.addStretch()

        copy_btn = QPushButton("Copy")
        copy_btn.setObjectName("primaryBtn")
        copy_btn.setFixedWidth(70)
        copy_btn.clicked.connect(lambda: self.copy_requested.emit(text_edit.toPlainText(), name))
        top_layout.addWidget(copy_btn)

        layout.addLayout(top_layout)

        text_edit = QTextEdit()
        text_edit.setReadOnly(True)
        text_edit.setFont(QFont("Cascadia Code", 11))
        layout.addWidget(text_edit)

        return {"widget": widget, "text": text_edit}

    def _create_tags_tab(self) -> dict:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(12)

        top_layout = QHBoxLayout()
        lang_label = QLabel("Style Tags")
        lang_label.setStyleSheet("color: #7aa2f7; font-weight: 600; font-size: 13px;")
        top_layout.addWidget(lang_label)
        top_layout.addStretch()

        copy_btn = QPushButton("Copy")
        copy_btn.setObjectName("primaryBtn")
        copy_btn.setFixedWidth(70)
        copy_btn.clicked.connect(self._copy_all_tags)
        top_layout.addWidget(copy_btn)
        layout.addLayout(top_layout)

        self.tags_container = QWidget()
        self.tags_layout = QVBoxLayout(self.tags_container)
        self.tags_layout.setContentsMargins(0, 0, 0, 0)
        self.tags_layout.setSpacing(8)
        self.tags_layout.addStretch()

        scroll = QScrollArea()
        scroll.setWidget(self.tags_container)
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        layout.addWidget(scroll)

        return {"widget": widget, "tags": []}

    def _copy_all_tags(self):
        all_tags = []
        for row_data in self.tab_tags.get("tags", []):
            for tag_text in row_data.get("texts", []):
                all_tags.append(tag_text)
        self.copy_requested.emit("\n".join(all_tags), "Tags")

    def _add_tag_pill(self, text: str, color: str, bg: str) -> QLabel:
        pill = QLabel(text)
        pill.setStyleSheet(f"""
            QLabel {{
                background-color: {bg};
                color: {color};
                border: 1px solid {color}40;
                border-radius: 12px;
                padding: 4px 12px;
                font-size: 12px;
                font-weight: 500;
            }}
        """)
        pill.setCursor(Qt.PointingHandCursor)
        pill.mousePressEvent = lambda e, t=text: self.copy_requested.emit(t, f"Tag: {t}")
        return pill

    def show_result(self, data: dict):
        self.status_label.setText("Analysis complete")
        self.status_label.setStyleSheet("color: #9ece6a; font-size: 12px; font-weight: 500;")

        zh_prompt = data.get("zh", {}).get("prompt", "")
        zh_analysis = data.get("zh", {}).get("analysis", "")
        self.tab_zh["text"].setPlainText(zh_prompt)
        if zh_analysis:
            self.tab_zh["text"].append(f"\n\n{'─' * 40}\n\n{zh_analysis}")

        en_prompt = data.get("en", {}).get("prompt", "")
        en_analysis = data.get("en", {}).get("analysis", "")
        self.tab_en["text"].setPlainText(en_prompt)
        if en_analysis:
            self.tab_en["text"].append(f"\n\n{'─' * 40}\n\n{en_analysis}")

        ja_prompt = data.get("ja", {}).get("prompt", "")
        ja_analysis = data.get("ja", {}).get("analysis", "")
        self.tab_ja["text"].setPlainText(ja_prompt)
        if ja_analysis:
            self.tab_ja["text"].append(f"\n\n{'─' * 40}\n\n{ja_analysis}")

        core = data.get("prompt_core", "")
        self.tab_core["text"].setPlainText(core)

        recreation = data.get("recreation_prompt", "")
        self.tab_recreation["text"].setPlainText(recreation)

        neg = data.get("negative_prompt", "")
        self.tab_negative["text"].setPlainText(neg)

        self._show_tags(data)

        self.tab_json["text"].setPlainText(json.dumps(data.get("json_prompt", {}), indent=2, ensure_ascii=False))

    def _show_tags(self, data: dict):
        while self.tags_layout.count() > 1:
            child = self.tags_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        self.tab_tags["tags"] = []
        lang_map = [
            ("zh_style_tags", "ZH"),
            ("en_style_tags", "EN"),
            ("ja_style_tags", "JA"),
        ]
        color_idx = 0
        for key, label in lang_map:
            tags = data.get(key, [])
            if not tags:
                continue
            row_widget = QWidget()
            row_widget.setStyleSheet("background: transparent;")
            row_layout = QHBoxLayout(row_widget)
            row_layout.setContentsMargins(0, 0, 0, 0)
            row_layout.setSpacing(6)

            lang_lbl = QLabel(f"[{label}]")
            lang_lbl.setStyleSheet(f"color: {STYLE_TAG_COLORS[color_idx % len(STYLE_TAG_COLORS)][0]}; font-weight: 600; font-size: 11px; background: transparent;")
            lang_lbl.setFixedWidth(30)
            row_layout.addWidget(lang_lbl)

            row_texts = []
            for tag in tags:
                c = STYLE_TAG_COLORS[color_idx % len(STYLE_TAG_COLORS)]
                pill = self._add_tag_pill(tag, c[0], c[1])
                row_layout.addWidget(pill)
                row_texts.append(tag)
                color_idx += 1

            row_layout.addStretch()
            self.tags_layout.insertWidget(self.tags_layout.count() - 1, row_widget)
            self.tab_tags["tags"].append({"texts": row_texts})

    def set_status(self, text: str, color: str = "#787c99"):
        self.status_label.setText(text)
        self.status_label.setStyleSheet(f"color: {color}; font-size: 12px; font-weight: 500;")

    def clear(self):
        for tab in [self.tab_zh, self.tab_en, self.tab_ja, self.tab_core, self.tab_recreation, self.tab_negative, self.tab_json]:
            tab["text"].clear()
        self._clear_tags()
        self.status_label.setText("Ready")
        self.status_label.setStyleSheet("color: #787c99; font-size: 12px;")

    def _clear_tags(self):
        while self.tags_layout.count() > 1:
            child = self.tags_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        self.tab_tags["tags"] = []
