import os

# Display Settings
WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720
WINDOW_TITLE = "CNC Machine"
FPS = 60

FONT_SIZE = 20
FONT_SIZE_SMALL = 16

SNAP_ON_BY_DEFAULT = True
GRID_SIZE = 10.0 
MIN_GRID_PIXELS = 15


# Sheet Settings
SHEET_WIDTH = 600.0
SHEET_HEIGHT = 400.0
ROTATE_STEP_DEGREES = 90.0


# Camera Settings
ZOOM_START = 2.0
ZOOM_MIN = 0.05
ZOOM_MAX = 50.0
ZOOM_STEP = 1.1

# Arc Settings
ARC_SEGMENT_DEGREES = 2.0

# Machine Code
CMD_UP = "UP"
CMD_DOWN = "DOWN" 
CMD_MOVE = "MOVE"
CMD_CUT = "CUT"
CMD_END = "END"
CODE_DECIMALS = 3
COMMENT_CHAR = '#'

# FOLDER SETTINGS
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PARTS_FOLDER = os.path.join(BASE_DIR, "parts")
SHEETS_FOLDER = os.path.join(BASE_DIR, "sheets")
OUTPUT_FOLDER = os.path.join(BASE_DIR, "output")

PART_EXTENSION = ".part"
SHEET_EXTENSION = ".sheet"
CODE_EXTENSION = ".cnc"


# Color
COLOR_BACKGROUND = (24, 26, 30)      
COLOR_GRID = (45, 48, 55)            
COLOR_AXIS_X = (140, 60, 60)         
COLOR_AXIS_Y = (60, 140, 60)         
COLOR_ENTITY = (230, 230, 230)       
COLOR_PREVIEW = (255, 180, 60)       
COLOR_SELECTED = (90, 200, 255)      
COLOR_SHEET_FILL = (32, 36, 42)      
COLOR_SHEET_BORDER = (120, 130, 150) 
COLOR_HUD_TEXT = (200, 205, 215)     
COLOR_STATUS = (120, 220, 140)       
COLOR_MENU_BG = (15, 17, 20)         
COLOR_CURSOR = (255, 120, 120)       
COLOR_INPUT_BG = (40, 44, 52)        
COLOR_INPUT_TEXT = (255, 255, 255)   

def format_number(value: float) -> str:
    text = f"{value:.4f}"
    text = text.rstrip("0").rstrip(".")
    if text in ("", "-0"):
        text = "0"
    return text

def snap(value: float) -> float:
    return round(value / GRID_SIZE) * GRID_SIZE

def ensure_folders() -> None:
    os.makedirs(PARTS_FOLDER, exist_ok=True)
    os.makedirs(SHEETS_FOLDER, exist_ok=True)
    os.makedirs(OUTPUT_FOLDER, exist_ok=True)
