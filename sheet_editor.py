import os, config, pygame

from camera import Camera
from sheet import Sheet
from part import Part
from placement import Placement
from line_entity import LineEntity
from circle_entity import CircleEntity
from code_gen import CodeGenerator
from text_input import TextInput



STATUS_FRAMES = config.FPS * 3

class SheetEditor:
    def __init__(self, screen_width: int, screen_height: int):
        self.sheet = Sheet()                 
        self.camera = Camera(screen_width, screen_height)
        self.camera.fit_rectangle(0, 0, self.sheet.width, self.sheet.height)
        self.dragging = False                      
        self.drag_offset = (0.0, 0.0)
        self.snap_enabled = config.SNAP_ON_BY_DEFAULT
        self.panning = False                       
        self.text_purpose = ""                    

        self.text_input: TextInput | None = None   
        self.selected: Placement | None = None    
        self.import_menu: list[str] | None = None  
        self.load_menu: list[str] | None = None

        self.status = ""
        self.status_frames_left = 0
        self.font = pygame.font.Font(None, config.FONT_SIZE + 4)
        self.font_small = pygame.font.Font(None, config.FONT_SIZE_SMALL + 4)

    def is_typing(self) -> bool:

        return (self.text_input is not None
                or self.import_menu is not None
                or self.load_menu is not None)

    def set_status(self, message: str) -> None:

        self.status = message
        self.status_frames_left = STATUS_FRAMES

    def snapped(self, wx: float, wy: float) -> tuple[float, float]:
        if self.snap_enabled:
            return (config.snap(wx), config.snap(wy))
        return (wx, wy)
    
    def handle_event(self, event) -> None:
        if self.text_input is not None:
            self.text_input.handle_event(event)
            if self.text_input.done:
                self._finish_text_input()
            return

        if self.import_menu is not None:
            self._handle_menu_key(event, self.import_menu, self._import_part)
            return

        if self.load_menu is not None:
            self._handle_menu_key(event, self.load_menu, self._load_sheet)
            return

        if event.type == pygame.MOUSEWHEEL:
            mouse_x, mouse_y = pygame.mouse.get_pos()
            self.camera.zoom_at(mouse_x, mouse_y,
                                config.ZOOM_STEP ** event.y)
            return

        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                self._handle_click(*self.camera.screen_to_world(*event.pos))
            elif event.button == 2:
                self.panning = True
            return

        if event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                self.dragging = False
            elif event.button == 2:
                self.panning = False
            return

        if event.type == pygame.MOUSEMOTION:
            if self.dragging and self.selected is not None:
                wx, wy = self.camera.screen_to_world(*event.pos)
                new_x = wx - self.drag_offset[0]
                new_y = wy - self.drag_offset[1]
                self.selected.x, self.selected.y = self.snapped(new_x, new_y)
            elif self.panning:
                self.camera.pan_pixels(*event.rel)
            return

        if event.type == pygame.KEYDOWN:
            self._handle_key(event)


    def _handle_click(self, wx: float, wy: float) -> None:
        for placement in reversed(self.sheet.placements):
            if placement.contains_points(wx, wy):
                self.selected = placement
                self.dragging = True
                self.drag_offset = (wx - placement.x, wy - placement.y)
                return
        self.selected = None


    def _handle_key(self, event) -> None:
        if event.key == pygame.K_i:
            self._open_import_menu()

        elif event.key == pygame.K_o:
            self._open_load_menu()

        elif event.key == pygame.K_s:
            self.text_purpose = "save"
            self.text_input = TextInput("Sheet name:", self.sheet.name)

        elif event.key == pygame.K_e:
            if not self.sheet.placements:
                self.set_status("Nothing to export - import a part first (I)")
            else:
                self.text_purpose = "export"
                self.text_input = TextInput("Job name:", self.sheet.name)

        elif event.key == pygame.K_g:
            self.snap_enabled = not self.snap_enabled
            self.set_status(f"Snap {'ON' if self.snap_enabled else 'OFF'}")

        elif self.selected is not None:
            if event.key == pygame.K_r:
                self.selected.rotation = (
                    self.selected.rotation + config.ROTATE_STEP_DEGREES
                ) % 360.0
            elif event.key == pygame.K_d:
                copy = Placement(
                    self.selected.part,
                    self.selected.x + config.GRID_SIZE * 2,
                    self.selected.y + config.GRID_SIZE * 2,
                    self.selected.rotation,
                )
                self.sheet.add_placement(copy)
                self.selected = copy
            elif event.key in (pygame.K_DELETE, pygame.K_x):
                self.sheet.remove_placement(self.selected)
                self.selected = None
            elif event.key == pygame.K_LEFT:
                self.selected.x -= config.GRID_SIZE
            elif event.key == pygame.K_RIGHT:
                self.selected.x += config.GRID_SIZE
            elif event.key == pygame.K_UP:
                self.selected.y += config.GRID_SIZE
            elif event.key == pygame.K_DOWN:
                self.selected.y -= config.GRID_SIZE


    def _finish_text_input(self) -> None:
        typed_name = self.text_input.text.strip()
        cancelled = self.text_input.cancelled
        purpose = self.text_purpose
        self.text_input = None
        self.text_purpose = ""

        if cancelled or not typed_name:
            self.set_status("Cancelled")
            return

        if purpose == "save":
            self.sheet.name = typed_name
            path = self.sheet.save(config.SHEETS_FOLDER)
            self.set_status(
                f"Saved -> {os.path.relpath(path, config.BASE_DIR)}")

        elif purpose == "export":
            generator = CodeGenerator()
            path, command_count = generator.export(
                self.sheet, config.OUTPUT_FOLDER, typed_name)
            self.set_status(
                f"Exported {command_count} commands -> "
                f"{os.path.relpath(path, config.BASE_DIR)}")


    def _open_import_menu(self) -> None:
        files = sorted(
            f for f in os.listdir(config.PARTS_FOLDER)
            if f.endswith(config.PART_EXTENSION)
        )
        if not files:
            self.set_status("No part files - draw one in the part editor (TAB)")
            return
        self.import_menu = files[:9]


    def _open_load_menu(self) -> None:
        files = sorted(
            f for f in os.listdir(config.SHEETS_FOLDER)
            if f.endswith(config.SHEET_EXTENSION)
        )
        if not files:
            self.set_status("No sheet files yet - press S to save one first")
            return
        self.load_menu = files[:9]


    def _handle_menu_key(self, event, menu: list[str], action) -> None:
        if event.type != pygame.KEYDOWN:
            return
        if event.key == pygame.K_ESCAPE:
            self.import_menu = None
            self.load_menu = None
            return
        index = event.key - pygame.K_1
        if 0 <= index < len(menu):
            filename = menu[index]
            self.import_menu = None
            self.load_menu = None
            action(filename)


    def _import_part(self, filename: str) -> None:
        path = os.path.join(config.PARTS_FOLDER, filename)
        try:
            part = Part.load(path)
        except (ValueError, OSError) as error:
            self.set_status(f"Import failed: {error}")
            return

        placement = Placement(
            part,
            *self.snapped(self.sheet.width / 2, self.sheet.height / 2),
        )
        self.sheet.add_placement(placement)
        self.selected = placement
        self.set_status(f"Placed '{part.name}' - drag it into position")


    def _load_sheet(self, filename: str) -> None:
        path = os.path.join(config.SHEETS_FOLDER, filename)
        try:
            self.sheet = Sheet.load(path, config.PARTS_FOLDER)
        except (ValueError, OSError) as error:
            self.set_status(f"Load failed: {error}")
            return

        self.selected = None
        self.camera.fit_rectangle(0, 0, self.sheet.width, self.sheet.height)

        if self.sheet.load_warnings:
            missing = ", ".join(self.sheet.load_warnings)
            self.set_status(f"Loaded with MISSING parts: {missing}")
        else:
            self.set_status(f"Loaded sheet '{self.sheet.name}' "
                            f"({len(self.sheet.placements)} placements)")


    def draw(self, screen) -> None:
        screen.fill(config.COLOR_BACKGROUND)
        self._draw_sheet(screen)
        self._draw_placements(screen)
        self._draw_selection_box(screen)
        self._draw_hud(screen)

        if self.import_menu is not None:
            self._draw_menu(screen, "Import part", self.import_menu)
        if self.load_menu is not None:
            self._draw_menu(screen, "Open sheet", self.load_menu)
        if self.text_input is not None:
            self.text_input.draw(screen, self.font)

        if self.status_frames_left > 0:
            self.status_frames_left -= 1


    def _draw_sheet(self, screen) -> None:
        top_left = self.camera.world_to_screen(0, self.sheet.height)
        bottom_right = self.camera.world_to_screen(self.sheet.width, 0)
        sheet_rect = pygame.Rect(
            top_left[0], top_left[1],
            bottom_right[0] - top_left[0],
            bottom_right[1] - top_left[1],
        )
        pygame.draw.rect(screen, config.COLOR_SHEET_FILL, sheet_rect)

        step = config.GRID_SIZE
        while step * self.camera.zoom < config.MIN_GRID_PIXELS:
            step *= 5

        x = 0.0
        while x <= self.sheet.width:
            sx = self.camera.world_to_screen(x, 0)[0]
            pygame.draw.line(screen, config.COLOR_GRID,
                            (sx, sheet_rect.top), (sx, sheet_rect.bottom))
            x += step
        y = 0.0
        while y <= self.sheet.height:
            sy = self.camera.world_to_screen(0, y)[1]
            pygame.draw.line(screen, config.COLOR_GRID,
                            (sheet_rect.left, sy), (sheet_rect.right, sy))
            y += step

        pygame.draw.rect(screen, config.COLOR_SHEET_BORDER, sheet_rect, 1)


    def _draw_placements(self, screen) -> None:
        for placement in self.sheet.placements:
            color = (config.COLOR_SELECTED if placement is self.selected
                    else config.COLOR_ENTITY)
            for entity in placement.transformed_entities():
                self._draw_one_entity(screen, entity, color)


    def _draw_one_entity(self, screen, entity, color) -> None:
        if isinstance(entity, LineEntity):
            start = self.camera.world_to_screen(entity.x1, entity.y1)
            end = self.camera.world_to_screen(entity.x2, entity.y2)
            pygame.draw.line(screen, color, start, end, 2)

        elif isinstance(entity, CircleEntity):
            center = self.camera.world_to_screen(entity.centerX, entity.centerY)
            radius_px = int(entity.radius * self.camera.zoom)
            if radius_px >= 1:
                width = 2 if radius_px > 2 else 1
                pygame.draw.circle(screen, color, center, radius_px, width)


    def _draw_selection_box(self, screen) -> None:
        if self.selected is None:
            return
        box = self.selected.bounding_box()
        if box is None:
            return
        min_x, min_y, max_x, max_y = box
        top_left = self.camera.world_to_screen(min_x, max_y)
        bottom_right = self.camera.world_to_screen(max_x, min_y)
        rect = pygame.Rect(
            top_left[0] - 3, top_left[1] - 3,
            bottom_right[0] - top_left[0] + 6,
            bottom_right[1] - top_left[1] + 6,
        )
        pygame.draw.rect(screen, config.COLOR_SELECTED, rect, 1)


    def _draw_hud(self, screen) -> None:
        if self.selected is not None:
            selection_text = (f"selected: {self.selected.part.name} "
                            f"@ ({config.format_number(self.selected.x)}, "
                            f"{config.format_number(self.selected.y)}) "
                            f"rot {config.format_number(self.selected.rotation)}")
        else:
            selection_text = "selected: none (click a part)"

        info_lines = [
            "SHEET LAYOUT   (TAB = switch to part editor)",
            (f"Sheet: {self.sheet.name}   "
            f"{config.format_number(self.sheet.width)} x "
            f"{config.format_number(self.sheet.height)}   "
            f"placements: {len(self.sheet.placements)}"),
            selection_text,
        ]
        y = 8
        for text in info_lines:
            surface = self.font.render(text, True, config.COLOR_HUD_TEXT)
            screen.blit(surface, (10, y))
            y += surface.get_height() + 4

        if self.status_frames_left > 0:
            surface = self.font.render(self.status, True, config.COLOR_STATUS)
            screen.blit(surface, (10, y))

        help_lines = [
            "click: select   drag: move   arrows: nudge   R rotate   D duplicate   DEL remove",
            "I import part   S save sheet   O open sheet   E EXPORT CODE   G snap",
        ]
        y = screen.get_height() - 8
        for text in reversed(help_lines):
            surface = self.font_small.render(text, True, config.COLOR_HUD_TEXT)
            y -= surface.get_height() + 2
            screen.blit(surface, (10, y))


    def _draw_menu(self, screen, title: str, entries: list[str]) -> None:
        menu_width = 420
        line_height = 26
        menu_height = 60 + line_height * len(entries)
        menu_rect = pygame.Rect(
            (screen.get_width() - menu_width) // 2,
            (screen.get_height() - menu_height) // 2,
            menu_width, menu_height,
        )
        pygame.draw.rect(screen, config.COLOR_MENU_BG, menu_rect)
        pygame.draw.rect(screen, config.COLOR_SHEET_BORDER, menu_rect, 1)

        header = self.font.render(
            f"{title} - press a number (ESC = cancel)",
            True, config.COLOR_HUD_TEXT)
        screen.blit(header, (menu_rect.x + 14, menu_rect.y + 12))

        y = menu_rect.y + 48
        for number, filename in enumerate(entries, start=1):
            line = self.font.render(f"{number})  {filename}",
                                    True, config.COLOR_ENTITY)
            screen.blit(line, (menu_rect.x + 24, y))
            y += line_height

