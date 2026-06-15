# Changelog

All notable changes to this project will be documented in this file.

## [0.2.0] - 2026-06-15

### Added
- Multi-language prompt output (Chinese, English, Japanese)
- Structured prompt types: Core, Recreation, Negative, Style Tags, JSON
- Drag and drop image selection
- Clipboard paste support (Ctrl+V)
- File browser for image selection
- History with thumbnails and timestamps
- API retry logic with 800ms/1800ms delays
- Connection test in settings
- Cancel analysis button
- Progress bar with phase indicators
- Dark theme UI (Tokyo Night style)
- One-click copy for all prompt types
- Double-click to retry failed analyses
- PyInstaller packaging for Windows
- MIT License

### Technical
- PyQt5 UI framework
- Async API calls via QThread
- Local JSON storage for config and history
- OpenAI-compatible vision API support
