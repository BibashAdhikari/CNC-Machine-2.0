import math, config
from typing import Type
from geometry import rotate_point

class CircleEntity:

    TYPE_ID = "CIRCLE"
    def __init__(self, centerX: float, centerY:float, radius: float):
        self.centerX = float(centerX)
        self.centerY = float(centerY)
        self.radius = float(radius)


    # -
    def to_text(self) -> str:
        return (
            f"{self.TYPE_ID} "
            f"{config.format_number(self.centerX)} {config.format_number(self.centerY)} "
            f" {config.format_number(self.radius)}"

        )


    @classmethod
    def from_text(cls, fields: list[str]) -> "CircleEntity":
        if len(fields) != 4:
            raise ValueError(f"3 numbers needed, got {fields}")
        return cls(
            float(fields[1]), #center X
            float(fields[2]), #center Y
            float(fields[3])  #radius
        )

    # -

    # --
    def transformed(self, dx:float, dy:float, angle:float) -> "CircleEntity":
        new_centerX, new_centerY = rotate_point(self.centerX, self.centerY, angle)
        return CircleEntity(
            new_centerX + dx,
            new_centerY + dy,
            self.radius
        )


    def points_for_cutting(self) -> list[tuple[float, float]]:

        steps = max(8, int(round(360.0 /config.ARC_SEGMENT_DEGREES)))
        points: list[tuple[float, float]] = []
        for i in range(steps + 1):
            angle = 2.0 * math.pi * i /steps
            x = self.centerX + self.radius * math.cos(angle)
            y = self.centerY + self.radius * math.sin(angle)
            points.append((x, y))
        return points


    def bounding_box(self) -> tuple[float, float, float, float]:

        return (
            self.centerX - self.radius,
            self.centerY - self.radius,
            self.centerX + self.radius,
            self.centerY + self.radius
        )
    
    def __repr__(self) -> str:
        return f"CircleEntity(center=({self.centerX}, {self.centerY}), radius={self.radius})"