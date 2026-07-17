

import sys


if sys.version_info < (3, 11):
    print("Sorry - this program needs Python 3.11 or newer.")
    print(f"You are running Python "
          f"{sys.version_info.major}.{sys.version_info.minor}.")
    print("Grab a newer Python from https://www.python.org/downloads/")
    sys.exit(1)          


try:
    import pygame
except ImportError:
    print("Pygame is not installed. Install it with:")
    print()
    print("    pip install pygame")
    print()
    print("...then run this program again.")
    sys.exit(1)

import config
from part_editor import PartEditor
from sheet_editor import SheetEditor


def main() -> None:
    """Set everything up, run the loop, shut down cleanly."""

    config.ensure_folders()

    pygame.init()                                    
    screen = pygame.display.set_mode(               
        (config.WINDOW_WIDTH, config.WINDOW_HEIGHT)
    )
    clock = pygame.time.Clock()                      

    editors = {
        "part": PartEditor(config.WINDOW_WIDTH, config.WINDOW_HEIGHT),
        "sheet": SheetEditor(config.WINDOW_WIDTH, config.WINDOW_HEIGHT),
    }
    mode = "part"                                    
    pygame.display.set_caption(f"{config.WINDOW_TITLE}  [{mode} mode]")

    running = True
    while running:

       
        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False
                continue

            active = editors[mode]

        
            if event.type == pygame.KEYDOWN and not active.is_typing():
                if event.key == pygame.K_TAB:
                    mode = "sheet" if mode == "part" else "part"  
                    pygame.display.set_caption(
                        f"{config.WINDOW_TITLE}  [{mode} mode]")
                    continue          
                if event.key == pygame.K_F1:
                    mode = "part"     
                    pygame.display.set_caption(
                        f"{config.WINDOW_TITLE}  [{mode} mode]")
                    continue
                if event.key == pygame.K_F2:
                    mode = "sheet"   
                    pygame.display.set_caption(
                        f"{config.WINDOW_TITLE}  [{mode} mode]")
                    continue

           
            active.handle_event(event)

     
        editors[mode].draw(screen)

       
        pygame.display.flip()

       
        clock.tick(config.FPS)

    
    pygame.quit()       
    print("Bye! Your files are in:")
    print(f"  parts  : {config.PARTS_FOLDER}")
    print(f"  sheets : {config.SHEETS_FOLDER}")
    print(f"  output : {config.OUTPUT_FOLDER}")


if __name__ == "__main__":
    main()
