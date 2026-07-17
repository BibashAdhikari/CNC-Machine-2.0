import config

class Camera:
    def __init__(self, screen_width: int, screen_height: int, zoom: float = config.ZOOM_START):
        self.screen_width = screen_width
        self.screen_height = screen_height


        self.centerX = 0.0
        self.centerY = 0.0

        self.zoom = zoom

    # -
    def world_to_screen(self, wx: float, wy: float,) -> tuple[int, int]:

        sx = self.screen_width / 2 + (wx - self.centerX) * self.zoom
        sy = self.screen_height / 2 - (wy - self.centerY) * self.zoom
        return (int(round(sx)), int(round(sy))) #round to the nearest int, due to pygame restrictions on pixels
    

    def screen_to_world(self, sx: float, sy: float) -> tuple[float, float]:
        wx = self.centerX + (sx - self.screen_width / 2) / self.zoom
        wy = self.centerY - (sy - self.screen_height / 2) / self.zoom
        return (wx, wy)
    # -


    # --
    def pan_pixels(self, dx_pixels: float, dy_pixels: float) -> None:

        self.centerX -= dx_pixels / self.zoom
        self.centerY += dy_pixels / self.zoom

    # --

    # ---
    def zoom_at(self, sx:float, sy:float, zoom_factor: float) -> None:

        anchorX, anchorY = self.screen_to_world(sx, sy)

        self.zoom *= zoom_factor
        self.zoom = max(config.ZOOM_MIN, min(config.ZOOM_MAX, self.zoom))

        self.centerX = anchorX - (sx - self.screen_width / 2) / self.zoom
        self.centerY = anchorY + (sy - self.screen_height / 2) / self.zoom
    # ---

    # ----
    def fit_rectangle(self, min_x: float, min_y: float, max_x: float, max_y: float, padding: float = 1.15) -> None:

        width = max(max_x - min_x, 0.001)
        height = max(max_y - min_y, 0.001)

        self.centerX = (min_x + max_x) / 2
        self.centerY = (min_y + max_y) / 2

        zoom_for_width = self.screen_width /( width * padding)
        zoom_for_height = self.screen_height / (height * padding)

        self.zoom = min(zoom_for_width, zoom_for_height)
        self.zoom = max(config.ZOOM_MIN, min(config.ZOOM_MAX, self.zoom))
    # ---- 