import pygame, os, math, config

from camera import Camera
from part import Part
from line_entity import LineEntity
from circle_entity import CircleEntity
from geometry import distance_between_points
from text_input import TextInput


STATUS_FRAMES = config.FPS * 3

class PartEditor:
    def __init__(self, screen_width: int, screen_height: int):
        self.part = Part()


        self.camera = Camera(screen_width, screen_height)
        self.camera.centerX = 60.0
        self.camera.centerY = 40.0


        self.tool = 'line'
        self.pending_point = None
        self.mouse_world = (0.0, 0.0)
        self.snap_enabled = config.SNAP_ON_BY_DEFAULT

        self.panning = False

        self.text_input: TextInput | None = None
        self.load_menu: list[str] | None = None

        self.status = ""
        self.status_frames_left = 0

        self.font = pygame.font.Font(None, config.FONT_SIZE + 4)
        self.font_small = pygame.font.Font(None, config.FONT_SIZE_SMALL)


    def is_typing(self) -> bool:
        return self.text_input is not None or self.load_menu is not None
    
    def set_status(self, message:str) -> None:
        self.status = message
        self.status_frames_left = STATUS_FRAMES
    
    def snapped(self, wx:float, wy:float) -> tuple[float, float]:
        if self.snap_enabled:
            return (config.snap(wx), config.snap(wy))
        return (wx, wy)
    


    def handle_event(self, event) -> None:

        if self.text_input is not None:
            self.text_input.handle_event(event)
            if self.text_input.done:
                self._finish_text_input()
            return
        
        if self.load_menu is not None:
            self._handle_load_menu_key(event)
            return
        
        if event.type == pygame.MOUSEWHEEL:
            mouse_x, mouse_y = pygame.mouse.get_pos()
            factor = config.ZOOM_STEP ** event.y
            self.camera.zoom_at(mouse_x, mouse_y, factor)
            return

        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:                       
                wx, wy = self.camera.screen_to_world(*event.pos)
                self._handle_click(*self.snapped(wx, wy))
            elif event.button == 3:                    
                self.pending_point = None
            elif event.button == 2:                     
                self.panning = True
            return
        
        if event.type == pygame.MOUSEBUTTONUP:
            if event.button == 2:                       
                self.panning = False
            return

        if event.type == pygame.MOUSEMOTION:
            self.mouse_world = self.camera.screen_to_world(*event.pos)
            if self.panning:
                self.camera.pan_pixels(*event.rel)
            return
        
        if event.type == pygame.KEYDOWN:
            self._handle_key(event)


    def _handle_click(self, wx: float, wy: float) -> None:
        if self.pending_point is None:
            self.pending_point = (wx, wy)
            return

        px, py = self.pending_point

        if self.tool == "line":
            if (wx, wy) != (px, py):
                self.part.add_entity(LineEntity(px, py, wx, wy))
                self.pending_point = (wx, wy)

        elif self.tool == "circle":
            radius = distance_between_points(px, py, wx, wy)
            if radius > 0.0001:
                self.part.add_entity(CircleEntity(px, py, radius))
            self.pending_point = None


    def _handle_key(self, event) -> None:
        if event.key == pygame.K_l:
            self.tool = "line"
            self.pending_point = None
        elif event.key == pygame.K_c:
            self.tool = "circle"
            self.pending_point = None
        elif event.key == pygame.K_g:
            self.snap_enabled = not self.snap_enabled
            self.set_status(f"Snap {'ON' if self.snap_enabled else 'OFF'}")
        elif event.key == pygame.K_u:
            self.part.remove_entity()
        elif event.key == pygame.K_x:
            self.part.clear()
            self.pending_point = None
            self.set_status("Part cleared")
        elif event.key == pygame.K_n:
            self.part = Part()
            self.pending_point = None
            self.set_status("New blank part")
        elif event.key == pygame.K_s:
            self.text_input = TextInput("Part name:", self.part.name)
        elif event.key == pygame.K_o:
            self._open_load_menu()
        elif event.key == pygame.K_ESCAPE:
            self.pending_point = None


    def _finish_text_input(self) -> None:
        typed_name = self.text_input.text.strip()
        cancelled = self.text_input.cancelled
        self.text_input = None

        if cancelled or not typed_name:
            self.set_status("Save cancelled")
            return

        self.part.name = typed_name
        path = self.part.save(config.PARTS_FOLDER)
        self.set_status(f"Saved -> {os.path.relpath(path, config.BASE_DIR)}")


    def _open_load_menu(self) -> None:
        files = sorted(
            f for f in os.listdir(config.PARTS_FOLDER)
            if f.endswith(config.PART_EXTENSION)
        )
        if not files:
            self.set_status("No part files yet - press S to save one first")
            return
        self.load_menu = files[:9]


    def _handle_load_menu_key(self, event) -> None:
        if event.type != pygame.KEYDOWN:
            return
        if event.key == pygame.K_ESCAPE:
            self.load_menu = None
            return

        index = event.key - pygame.K_1
        if 0 <= index < len(self.load_menu):
            self._load_part(self.load_menu[index])
            self.load_menu = None


    def _load_part(self, filename: str) -> None:
        path = os.path.join(config.PARTS_FOLDER, filename)
        try:
            self.part = Part.load(path)
        except (ValueError, OSError) as error:
            self.set_status(f"Load failed: {error}")
            return

        self.pending_point = None
        self.set_status(f"Loaded '{self.part.name}' "
                        f"({len(self.part.entities)} entities)")

        box = self.part.bounding_box()
        if box is not None:
            self.camera.fit_rectangle(*box)


    def draw(self, screen) -> None:
        screen.fill(config.COLOR_BACKGROUND)
        self._draw_grid(screen)
        self._draw_entities(screen)
        self._draw_preview(screen)
        self._draw_hud(screen)

        if self.load_menu is not None:
            self._draw_load_menu(screen)
        if self.text_input is not None:
            self.text_input.draw(screen, self.font)

        if self.status_frames_left > 0:
            self.status_frames_left -= 1


    def _draw_grid(self, screen) -> None:
        left_x, top_y = self.camera.screen_to_world(0, 0)
        right_x, bottom_y = self.camera.screen_to_world(
            screen.get_width(), screen.get_height()
        )

        step = config.GRID_SIZE
        while step * self.camera.zoom < config.MIN_GRID_PIXELS:
            step *= 5

        x = math.floor(left_x / step) * step
        while x <= right_x:
            sx = self.camera.world_to_screen(x, 0)[0]
            pygame.draw.line(screen, config.COLOR_GRID,
                            (sx, 0), (sx, screen.get_height()))
            x += step

        y = math.floor(bottom_y / step) * step
        while y <= top_y:
            sy = self.camera.world_to_screen(0, y)[1]
            pygame.draw.line(screen, config.COLOR_GRID,
                            (0, sy), (screen.get_width(), sy))
            y += step

        origin_sx, origin_sy = self.camera.world_to_screen(0, 0)
        pygame.draw.line(screen, config.COLOR_AXIS_Y,
                        (origin_sx, 0), (origin_sx, screen.get_height()))
        pygame.draw.line(screen, config.COLOR_AXIS_X,
                        (0, origin_sy), (screen.get_width(), origin_sy))


    def _draw_entities(self, screen) -> None:
        for entity in self.part.entities:
            self._draw_one_entity(screen, entity, config.COLOR_ENTITY)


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


    def _draw_preview(self, screen) -> None:
        mouse = self.snapped(*self.mouse_world)

        if self.pending_point is not None:
            if self.tool == "line":
                start = self.camera.world_to_screen(*self.pending_point)
                end = self.camera.world_to_screen(*mouse)
                pygame.draw.line(screen, config.COLOR_PREVIEW, start, end, 1)
            elif self.tool == "circle":
                radius = distance_between_points(*self.pending_point, *mouse)
                center = self.camera.world_to_screen(*self.pending_point)
                radius_px = int(radius * self.camera.zoom)
                if radius_px >= 1:
                    pygame.draw.circle(screen, config.COLOR_PREVIEW,
                                    center, radius_px, 1)

        cx, cy = self.camera.world_to_screen(*mouse)
        size = 6
        pygame.draw.line(screen, config.COLOR_CURSOR,
                        (cx - size, cy), (cx + size, cy))
        pygame.draw.line(screen, config.COLOR_CURSOR,
                        (cx, cy - size), (cx, cy + size))


    def _draw_hud(self, screen) -> None:
        mouse = self.snapped(*self.mouse_world)

        info_lines = [
            "PART EDITOR   (TAB = switch to sheet layout)",
            (f"Part: {self.part.name}   "
            f"entities: {len(self.part.entities)}   "
            f"tool: {self.tool.upper()}   "
            f"snap: {'ON' if self.snap_enabled else 'OFF'}"),
            (f"mouse: {config.format_number(mouse[0])}, "
            f"{config.format_number(mouse[1])}   "
            f"zoom: {self.camera.zoom:.2f}"),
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
            "left click: point   right click: cancel   wheel: zoom   middle drag: pan",
            "L line   C circle   G snap   U undo   X clear   N new   S save   O open",
        ]
        y = screen.get_height() - 8
        for text in reversed(help_lines):
            surface = self.font_small.render(text, True, config.COLOR_HUD_TEXT)
            y -= surface.get_height() + 2
            screen.blit(surface, (10, y))


    def _draw_load_menu(self, screen) -> None:
        menu_width = 420
        line_height = 26
        menu_height = 60 + line_height * len(self.load_menu)
        menu_rect = pygame.Rect(
            (screen.get_width() - menu_width) // 2,
            (screen.get_height() - menu_height) // 2,
            menu_width, menu_height,
        )
        pygame.draw.rect(screen, config.COLOR_MENU_BG, menu_rect)
        pygame.draw.rect(screen, config.COLOR_SHEET_BORDER, menu_rect, 1)

        title = self.font.render("Open part - press a number (ESC = cancel)",
                                True, config.COLOR_HUD_TEXT)
        screen.blit(title, (menu_rect.x + 14, menu_rect.y + 12))

        y = menu_rect.y + 48
        for number, filename in enumerate(self.load_menu, start=1):
            line = self.font.render(f"{number})  {filename}",
                                    True, config.COLOR_ENTITY)
            screen.blit(line, (menu_rect.x + 24, y))
            y += line_height
