import os
from PyQt5.QtWidgets import QLabel, QVBoxLayout, QWidget, QFileDialog
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QPixmap, QDragEnterEvent, QDropEvent, QPainter, QColor

SUPPORTED_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp"}

class ImageDropZone(QWidget):
    image_selected = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAcceptDrops(True)
        self.setMinimumWidth(300)
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)

        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setText(
            "<span style='color:#787c99; font-size:28px;'>+</span><br><br>"
            "<span style='color:#787c99; font-size:13px;'>Drop image here</span><br>"
            "<span style='color:#565f89; font-size:11px;'>or click to browse</span>"
        )
        self.image_label.setStyleSheet("""
            QLabel {
                border: 2px dashed #3b3f5c;
                border-radius: 12px;
                padding: 50px 20px;
                background-color: #24283b;
            }
            QLabel:hover {
                border-color: #7aa2f7;
                background-color: #2f3354;
            }
        """)
        self.image_label.setWordWrap(True)
        self.image_label.mousePressEvent = self._browse_file
        layout.addWidget(self.image_label)

        self.preview_label = QLabel()
        self.preview_label.setAlignment(Qt.AlignCenter)
        self.preview_label.setStyleSheet("background: transparent; border: none;")
        self.preview_label.mousePressEvent = self._browse_file
        self.preview_label.hide()
        layout.addWidget(self.preview_label)

    def _browse_file(self, event=None):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select Image", "",
            "Images (*.png *.jpg *.jpeg *.webp *.gif *.bmp)"
        )
        if file_path:
            self._set_image(file_path)

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            self.image_label.setStyleSheet("""
                QLabel {
                    border: 2px solid #7aa2f7;
                    border-radius: 12px;
                    padding: 50px 20px;
                    background-color: #7aa2f715;
                }
            """)

    def dragLeaveEvent(self, event):
        self.image_label.setStyleSheet("""
            QLabel {
                border: 2px dashed #3b3f5c;
                border-radius: 12px;
                padding: 50px 20px;
                background-color: #24283b;
            }
            QLabel:hover {
                border-color: #7aa2f7;
                background-color: #2f3354;
            }
        """)

    def dropEvent(self, event: QDropEvent):
        self.image_label.setStyleSheet("""
            QLabel {
                border: 2px dashed #3b3f5c;
                border-radius: 12px;
                padding: 50px 20px;
                background-color: #24283b;
            }
            QLabel:hover {
                border-color: #7aa2f7;
                background-color: #2f3354;
            }
        """)
        for url in event.mimeData().urls():
            path = url.toLocalFile()
            if os.path.splitext(path)[1].lower() in SUPPORTED_EXTS:
                self._set_image(path)
                break

    def _set_image(self, path: str):
        pixmap = QPixmap(path)
        if pixmap.isNull():
            return
        scaled = pixmap.scaled(380, 350, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.preview_label.setPixmap(scaled)
        self.preview_label.setToolTip("Click to select another image")
        self.preview_label.setCursor(Qt.PointingHandCursor)
        self.preview_label.show()
        self.image_label.hide()
        self.image_selected.emit(path)
