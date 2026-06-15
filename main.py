import sys
from PyQt5.QtWidgets import QApplication
from prompt_card.ui.main_window import MainWindow

def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Image-to-Prompt Tool")
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
