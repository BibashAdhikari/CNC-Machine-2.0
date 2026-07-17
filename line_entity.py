import config
from geometry import rotate_point


class LineEntity:

    TYPE_ID = "LINE"

    def __init__(self, x1:float, y1:float, x2:float, y2:float):
        self.x1 = float(x1)
        self.y1 = float(y1)
        self.x2 = float(x2)
        self.y2 = float(y2)

    
    # Saves and loads 
    # -
    def to_text(self) -> str:
        return (
            f"{self.TYPE_ID} "
            f"{config.format_number(self.x1)} {config.format_number(self.y1)} "
            f"{config.format_number(self.x2)} {config.format_number(self.y2)}"
        )


    @classmethod
    def from_text(cls, fields: list[str]) -> "LineEntity":
        if len(fields) != 5:
            raise ValueError(f"A line needs 4 numbers, got {fields}")
        return cls(
            float(fields[1]),
            float(fields[2]),
            float(fields[3]),
            float(fields[4])
        )
    # -

    # geometry
    # --
    def transformed(self, dx: float, dy: float, angle: float) -> "LineEntity":
        rx1, ry1 = rotate_point(self.x1, self.y1, angle)
        rx2, ry2 = rotate_point(self.x2, self.y2, angle)

        return LineEntity(rx1 + dx, ry1 + dy, rx2 + dx, ry2 + dy)
    

    def points_for_cutting(self) -> list[tuple[float, float]]:

        return [(self.x1, self.y1), (self.x2, self.y2)]


    def bounding_box(self) -> tuple[float, float, float, float]:

        return (
            min(self.x1, self.x2),
            min(self.y1, self.y2),
            max(self.x1, self.x2),
            max(self.y1, self.y2)
        )
    
    def __repr__(self) -> str:

        return f"LineEntity({self.x1}, {self.y1}, {self.x2}, {self.y2})"
    # --