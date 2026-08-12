from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / 'assets'
DATA_DIR = BASE_DIR / 'data'
LOG_DIR = BASE_DIR / 'logs'
DB_FILE = DATA_DIR / 'rpa_logs.db'

SCREEN_WIDTH = 1024
SCREEN_HEIGHT = 768
FPS = 60
OLLAMA_URL = 'http://localhost:11434/api/chat'
OLLAMA_MODEL = 'llama3.2:3b'
OLLAMA_TIMEOUT = 60

BACKGROUND = ASSETS_DIR / 'background.png'
ICON_FILES = {
    'Calculator': ASSETS_DIR / 'calculator.png',
    'Notepad': ASSETS_DIR / 'notepad.png',
    'File Manager': ASSETS_DIR / 'file_manager.png',
    'Trash': ASSETS_DIR / 'trash.png',
}
