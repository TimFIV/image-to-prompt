import base64
import json
import requests
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QFormLayout, QMessageBox, QFrame
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal
from prompt_card.config import AppConfig
from prompt_card.api_client import normalize_url

RED_TEST_IMAGE = "iVBORw0KGgoAAAANSUhEUgAAAAQAAAAECAYAAACp8Z5+AAAAEklEQVR4nGP4z8DwHxkzkC4AADxAH+HggXe0AAAAAElFTkSuQmCC"

class TestWorker(QThread):
    finished = pyqtSignal(bool, str)

    def __init__(self, base_url: str, api_key: str, model: str):
        super().__init__()
        self.base_url = base_url
        self.api_key = api_key
        self.model = model

    def run(self):
        try:
            url = normalize_url(self.base_url)
            payload = {
                "model": self.model,
                "temperature": 0.18,
                "max_tokens": 256,
                "messages": [{"role": "user", "content": [
                    {"type": "text", "text": "Describe this image briefly."},
                    {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{RED_TEST_IMAGE}"}}
                ]}]
            }
            headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
            resp = requests.post(url, json=payload, headers=headers, timeout=30)
            resp.raise_for_status()
            data = resp.json()
            content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
            if content:
                self.finished.emit(True, f"Connection OK. Model response: {content[:80]}...")
            else:
                self.finished.emit(False, "Connection OK but model returned empty response.")
        except Exception as e:
            self.finished.emit(False, f"Connection failed: {e}")


class ConfigDialog(QDialog):
    def __init__(self, config: AppConfig, parent=None):
        super().__init__(parent)
        self.config = config
        self.test_worker = None
        self.setWindowTitle("API Configuration")
        self.setMinimumWidth(480)
        self.setModal(True)
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        layout.setContentsMargins(24, 24, 24, 24)

        header = QLabel("Configure Vision API")
        header.setStyleSheet("font-size: 18px; font-weight: bold; color: #7aa2f7; margin-bottom: 4px;")
        layout.addWidget(header)

        subtitle = QLabel("Enter your OpenAI-compatible endpoint details")
        subtitle.setStyleSheet("color: #787c99; font-size: 12px; margin-bottom: 8px;")
        layout.addWidget(subtitle)

        form = QFormLayout()
        form.setSpacing(12)
        form.setLabelAlignment(Qt.AlignRight)

        label_style = "color: #c0caf5; font-weight: 500;"

        url_label = QLabel("Base URL:")
        url_label.setStyleSheet(label_style)
        self.base_url_input = QLineEdit(self.config.base_url)
        self.base_url_input.setPlaceholderText("http://127.0.0.1:8080/v1")
        form.addRow(url_label, self.base_url_input)

        key_label = QLabel("API Key:")
        key_label.setStyleSheet(label_style)
        self.api_key_input = QLineEdit(self.config.api_key)
        self.api_key_input.setPlaceholderText("sk-...")
        self.api_key_input.setEchoMode(QLineEdit.Password)
        form.addRow(key_label, self.api_key_input)

        model_label = QLabel("Model:")
        model_label.setStyleSheet(label_style)
        self.model_input = QLineEdit(self.config.model)
        self.model_input.setPlaceholderText("gpt-4o")
        form.addRow(model_label, self.model_input)

        layout.addLayout(form)

        self.test_result_label = QLabel("")
        self.test_result_label.setStyleSheet("font-size: 12px; background: transparent;")
        self.test_result_label.setWordWrap(True)
        self.test_result_label.hide()
        layout.addWidget(self.test_result_label)

        sep = QFrame()
        sep.setObjectName("separator")
        sep.setFrameShape(QFrame.HLine)
        layout.addWidget(sep)

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)

        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)

        self.test_btn = QPushButton("Test Connection")
        self.test_btn.clicked.connect(self._test_connection)
        btn_layout.addWidget(self.test_btn)

        btn_layout.addStretch()

        save_btn = QPushButton("Save")
        save_btn.setObjectName("primaryBtn")
        save_btn.setDefault(True)
        save_btn.clicked.connect(self._save)
        save_btn.setMinimumWidth(100)
        btn_layout.addWidget(save_btn)

        layout.addLayout(btn_layout)

    def _test_connection(self):
        base_url = self.base_url_input.text().strip()
        api_key = self.api_key_input.text().strip()
        model = self.model_input.text().strip()

        if not base_url or not api_key or not model:
            QMessageBox.warning(self, "Error", "Please fill in all fields before testing.")
            return

        self.test_btn.setEnabled(False)
        self.test_btn.setText("Testing...")
        self.test_result_label.hide()

        self.test_worker = TestWorker(base_url, api_key, model)
        self.test_worker.finished.connect(self._on_test_done)
        self.test_worker.start()

    def _on_test_done(self, success: bool, message: str):
        self.test_btn.setEnabled(True)
        self.test_btn.setText("Test Connection")
        self.test_result_label.show()
        if success:
            self.test_result_label.setText(f"✓ {message}")
            self.test_result_label.setStyleSheet("color: #9ece6a; font-size: 12px; background: transparent;")
        else:
            self.test_result_label.setText(f"✗ {message}")
            self.test_result_label.setStyleSheet("color: #f7768e; font-size: 12px; background: transparent;")

    def _save(self):
        self.config.base_url = self.base_url_input.text().strip()
        self.config.api_key = self.api_key_input.text().strip()
        self.config.model = self.model_input.text().strip()

        if not self.config.base_url:
            QMessageBox.warning(self, "Error", "Base URL is required.")
            return
        if not self.config.api_key:
            QMessageBox.warning(self, "Error", "API Key is required.")
            return
        if not self.config.model:
            QMessageBox.warning(self, "Error", "Model name is required.")
            return

        self.config.save()
        self.accept()
