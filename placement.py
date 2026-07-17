import config


class Placement:
    def __init__(self, part, x:float = 0.0, y:float = 0.0, rotation:float =0.0):
        self.part = part
        self.x = float(x)
        self.y = float(y)
        self.rotation = float(rotation)

    

    def transformed_entities(self) -> list:

        return [
            entity.transformed(self.x, self.y, self.rotation)
            for entity in self.part.entities
        ]
    
    
    def bounding_box(self):

        entities = self.transformed_entities()
        if not entities:
            return None
        
        min_x, min_y, max_x, max_y = entities[0].bounding_box()
        for entity in entities[1:]:
            e_min_x, e_min_y, e_max_x, e_max_y = entity.bounding_box()
            min_x = min(min_x, e_min_x)
            min_y = min(min_y, e_min_y)
            max_x = max(max_x, e_max_x)
            max_y = max(max_y, e_max_y)
        return (min_x, min_y, max_x, max_y)
    

    def contains_points(self, wx:float, wy:float, margin:float = 2.0) -> bool:

        box = self.bounding_box()
        if box is None:
            return False
        min_x, min_y, max_x, max_y = box
        return (min_x - margin <= wx <= max_x + margin and min_y - margin <= wy <= max_y + margin)
    
    def to_text(self) -> str:

        return(
            f"PLACE {self.part.name} "
            f"{config.format_number(self.x)} "
            f"{config.format_number(self.y)} "
            f"{config.format_number(self.rotation)}"
        )
    

    def __repr__(self) -> str:
        return (f"Placement('{self.part.name}' at ({self.x}, {self.y}), rotation={self.rotation})")