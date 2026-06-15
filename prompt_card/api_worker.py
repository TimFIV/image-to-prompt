from PyQt5.QtCore import QThread, pyqtSignal
from prompt_card.api_client import analyze_image
from prompt_card.config import AppConfig

PHASES = [
    ("preparing", 20),
    ("calling_api", 50),
    ("parsing", 80),
    ("done", 100),
]

class ApiWorker(QThread):
    finished = pyqtSignal(dict)
    error = pyqtSignal(str)
    progress = pyqtSignal(str, int)
    phase_changed = pyqtSignal(str)

    def __init__(self, image_path: str, config: AppConfig, parent=None):
        super().__init__(parent)
        self.image_path = image_path
        self.config = config

    def run(self):
        try:
            self.phase_changed.emit("preparing")
            self.progress.emit("Encoding image...", 15)

            self.phase_changed.emit("calling_api")
            self.progress.emit("Calling vision API...", 30)

            result = analyze_image(self.image_path, self.config)

            self.phase_changed.emit("parsing")
            self.progress.emit("Parsing result...", 90)

            self.progress.emit("Done", 100)
            self.finished.emit(result)
        except Exception as e:
            self.error.emit(str(e))
