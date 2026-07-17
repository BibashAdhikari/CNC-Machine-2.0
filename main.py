"""
main.py
=======
THE ENTRY POINT. This is the file you actually run:

    python main.py

WHAT THIS FILE DOES (and the little that it does NOT do):
    * checks you are on Python 3.11+ and that pygame is installed,
      with FRIENDLY error messages instead of scary tracebacks
    * opens the window and creates the two editors:
          PartEditor   -- draw shapes           (part_editor.py)
          SheetEditor  -- arrange + export      (sheet_editor.py)
    * runs the classic game loop:  events -> update -> draw -> repeat
    * switches between the two modes when you press TAB (or F1 / F2)

    All the real behavior lives inside the editor classes. main.py is
    just the traffic cop standing between pygame and them.

THE GAME LOOP, in one breath:
    60 times per second we ask pygame "what happened?" (events), hand
    each event to whichever editor is active, ask that editor to repaint
    the window, show the result, and wait for the next tick. That's the
    whole program.

Written for Python 3.11.
"""

import sys

# ---------------------------------------------------------------------------
# STEP 0: FRIENDLY ENVIRONMENT CHECKS (before importing anything fancy)
# ---------------------------------------------------------------------------

# sys.version_info is a tuple like (3, 11, 4, ...). Tuple comparison works
# element by element, so this reads exactly like it sounds.
if sys.version_info < (3, 11):
    print("Sorry - this program needs Python 3.11 or newer.")
    print(f"You are running Python "
          f"{sys.version_info.major}.{sys.version_info.minor}.")
    print("Grab a newer Python from https://www.python.org/downloads/")
    sys.exit(1)          # non-zero exit code = "something went wrong"

# pygame is the only third-party package. If it is missing, tell the user
# HOW TO FIX IT instead of dumping a ModuleNotFoundError on them.
try:
    import pygame
except ImportError:
    print("Pygame is not installed. Install it with:")
    print()
    print("    pip install pygame")
    print()
    print("...then run this program again.")
    sys.exit(1)

# Our own modules (safe to import now that the checks passed).
import config
from part_editor import PartEditor
from sheet_editor import SheetEditor


def main() -> None:
    """Set everything up, run the loop, shut down cleanly."""

    # Make sure parts/, sheets/ and output/ exist before anyone needs them.
    config.ensure_folders()

    # ----- pygame boilerplate -----
    pygame.init()                                    # wake up all of pygame
    screen = pygame.display.set_mode(                # open the window
        (config.WINDOW_WIDTH, config.WINDOW_HEIGHT)
    )
    clock = pygame.time.Clock()                      # paces the loop at FPS

    # ----- create both editors ONCE -----
    # They live for the whole session, so your half-drawn part is still
    # there when you TAB over to the sheet and back.
    editors = {
        "part": PartEditor(config.WINDOW_WIDTH, config.WINDOW_HEIGHT),
        "sheet": SheetEditor(config.WINDOW_WIDTH, config.WINDOW_HEIGHT),
    }
    mode = "part"                                    # start in the part editor
    pygame.display.set_caption(f"{config.WINDOW_TITLE}  [{mode} mode]")

    # ----- THE MAIN LOOP -----
    running = True
    while running:

        # ---- 1) EVENTS: everything the user did since last frame ----
        for event in pygame.event.get():

            # Clicking the window's X button.
            if event.type == pygame.QUIT:
                running = False
                continue

            # 'active' is looked up fresh for every event, so if one event
            # switches the mode, the NEXT event already goes to the new
            # editor instead of the old one.
            active = editors[mode]

            # ---- mode switching keys ----
            # Guarded by is_typing(): while you are typing a name into a
            # TextInput bar (or picking from a menu), TAB must NOT yank
            # you into the other editor mid-word.
            if event.type == pygame.KEYDOWN and not active.is_typing():
                if event.key == pygame.K_TAB:
                    mode = "sheet" if mode == "part" else "part"  # toggle
                    pygame.display.set_caption(
                        f"{config.WINDOW_TITLE}  [{mode} mode]")
                    continue          # the editors never see the TAB itself
                if event.key == pygame.K_F1:
                    mode = "part"     # F1 = jump straight to part editor
                    pygame.display.set_caption(
                        f"{config.WINDOW_TITLE}  [{mode} mode]")
                    continue
                if event.key == pygame.K_F2:
                    mode = "sheet"    # F2 = jump straight to sheet layout
                    pygame.display.set_caption(
                        f"{config.WINDOW_TITLE}  [{mode} mode]")
                    continue

            # Everything else is the active editor's business.
            active.handle_event(event)

        # ---- 2) DRAW: ask the active editor to paint the window ----
        editors[mode].draw(screen)

        # ---- 3) SHOW IT: swap the finished frame onto the monitor ----
        # (pygame draws to a hidden buffer; flip() makes it visible.
        #  Drawing to a hidden buffer first is what prevents flicker.)
        pygame.display.flip()

        # ---- 4) WAIT: sleep just long enough to hold steady FPS ----
        clock.tick(config.FPS)

    # ----- CLEAN SHUTDOWN -----
    pygame.quit()        # close the window and release pygame's resources
    print("Bye! Your files are in:")
    print(f"  parts  : {config.PARTS_FOLDER}")
    print(f"  sheets : {config.SHEETS_FOLDER}")
    print(f"  output : {config.OUTPUT_FOLDER}")


# This classic guard means "only run main() when this file is executed
# directly" -- so importing main.py (e.g. from a test) does NOT suddenly
# open a game window.
if __name__ == "__main__":
    main()
