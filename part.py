import os, config

from line_entity import LineEntity 
from circle_entity import CircleEntity


ENTITY_TYPES = {
    CircleEntity.TYPE_ID: CircleEntity,
    LineEntity.TYPE_ID: LineEntity
}

def entity_from_text(text: str):

    text = text.strip()

    if not text or text.startswith(config.COMMENT_CHAR):
        return None
    
    fields = text.split()
    type_id = fields[0].upper()

    if type_id not in ENTITY_TYPES:
        raise ValueError(f"Unknown entity type: {type_id}")
    
    entity_class = ENTITY_TYPES[type_id]
    return entity_class.from_text(fields)


class Part:
    def __init__(self, name:str = "untitled"):
        self.name = name
        self.entities: list = []

    
    # -
    def add_entity(self, entity) -> None:
        self.entities.append(entity)

    
    def remove_entity(self) -> None:
        if self.entities:
            self.entities.pop()
    

    def clear(self) -> None:
        self.entities = []
    # -

    def bounding_box(self):

        if not self.entities:
            return None
        
        min_x, min_y, max_x, max_y = self.entities[0].bounding_box()
        for entity in self.entities[1:]:
            e_min_x, e_min_y, e_max_x, e_max_y = entity.bounding_box()
            min_x = min(min_x, e_min_x)
            min_y = min(min_y, e_min_y)
            max_x = max(max_x, e_max_x)
            max_y = max(max_y, e_max_y)
        return min_x, min_y, max_x, max_y
    
    def save(self, folder:str) -> str:

        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, self.name + config.PART_EXTENSION)

        lines: list[str] = []

        lines.append(f"{config.COMMENT_CHAR} Part File - custom CAD format")
        lines.append(f"{config.COMMENT_CHAR} LINE x1 y1 x2 y2  = LINE")
        lines.append(f"{config.COMMENT_CHAR} CIRCLE cx cy r    = Circle")
        lines.append(f"PART {self.name}")

        for entity in self.entities:
            lines.append(entity.to_text())
        
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        
        return path


    @classmethod
    def load(cls, path: str) -> "Part":

        fallback_name = os.path.splitext(os.path.basename(path))[0]
        part = cls(fallback_name)

        with open(path, 'r', encoding='utf-8') as f:
            for line_number, raw_line in enumerate(f, start=1):
                stripped = raw_line.strip()

                if stripped.upper().startswith("PART"):
                    fields = stripped.split()
                    if len(fields) >= 2:
                        part.name = fields[1]
                    continue
                
                try:
                    entity = entity_from_text(stripped)
                except ValueError as error:

                    raise ValueError(
                        f"{os.path.basename(path)}, line {line_number}: {error}"
                    ) from error
                
                if entity is not None:
                    part.add_entity(entity)

        return part
    

    def __repr__(self) -> str:
        return f"Part('{self.name}', {len(self.entities)} entities)"
                    