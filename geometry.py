import math


def rotate_point(x: float, y: float, angle: float) -> tuple[float, float]:
    if angle == 0.0: # skips the trignometry calculations
        return x, y 
    
    rad = math.radians(angle) #Changes the angle from degrees to radians
    cos_a = math.cos(rad)
    sin_a = math.sin(rad)
    x_new = x * cos_a - y * sin_a
    y_new = x * sin_a + y * cos_a
    return (x_new, y_new)


def distance_between_points(x1: float, y1: float, x2: float, y2: float) -> float:\
#gets the distance between two points
    dx = x2 - x1
    dy = y2 - y1
    return math.sqrt(dx * dx + dy * dy)