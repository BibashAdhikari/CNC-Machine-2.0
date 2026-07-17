import os, config


from part import Part
from placement import Placement

class Sheet:
    def __init__(self, name: str = "untitled_sheet", width: float = config.SHEET_WIDTH, height: float = config.SHEET_HEIGHT):

        self.name = name
        self.width = width
        self.height = height
        self.placements: list[Placement] = []
        self.load_warnings: list[str] = []


    def add_placement(self, placement: Placement) -> None:
        """Drop another part copy onto the sheet."""
        self.placements.append(placement)

    def remove_placement(self, placement: Placement) -> None:
        """Take a placement off the sheet (Delete key on a selection)."""
        if placement in self.placements:
            self.placements.remove(placement)

    def save(self, folder: str) -> str:
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, self.name + config.SHEET_EXTENSION)

        lines: list[str] = []
        lines.append(f"{config.COMMENT_CHAR} Sheet file - custom layout format")
        lines.append(f"{config.COMMENT_CHAR} SHEET name width height")
        lines.append(f"{config.COMMENT_CHAR} PLACE partname x y rotation")
        lines.append(
            f"SHEET {self.name} "
            f"{config.format_number(self.width)} "
            f"{config.format_number(self.height)}"
        )
        for placement in self.placements:
            lines.append(placement.to_text())
        
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        return path


    @classmethod
    def load(cls, path: str, parts_folder: str) -> "Sheet":
        fallback_name = os.path.splitext(os.path.basename(path))[0]
        sheet = cls(name=fallback_name)
        loaded_parts: dict[str, Part] = {}

        with open(path, "r", encoding="utf-8") as f:
            for line_number, raw_line in enumerate(f, start=1):
                stripped = raw_line.strip()

                if not stripped or stripped.startswith(config.COMMENT_CHAR):
                    continue

                fields = stripped.split()
                keyword = fields[0].upper()

                if keyword == "SHEET":
                    if len(fields) >= 4:
                        sheet.name = fields[1]
                        sheet.width = float(fields[2])
                        sheet.height = float(fields[3])
                    continue

                if keyword == "PLACE":
                    if len(fields) != 5:
                        raise ValueError(
                            f"{os.path.basename(path)}, line {line_number}: "
                            f"PLACE needs 'name x y rotation', got: {stripped}"
                        )

                    part_name = fields[1]

                    if part_name not in loaded_parts:
                        part_path = os.path.join(
                            parts_folder, part_name + config.PART_EXTENSION
                        )

                        if not os.path.exists(part_path):
                            sheet.load_warnings.append(part_name)
                            continue

                        loaded_parts[part_name] = Part.load(part_path)

                    sheet.add_placement(Placement(
                        loaded_parts[part_name],
                        x=float(fields[2]),
                        y=float(fields[3]),
                        rotation=float(fields[4]),
                    ))
                    continue

                raise ValueError(
                    f"{os.path.basename(path)}, line {line_number}: "
                    f"unknown keyword '{fields[0]}'"
                )
        return sheet

    def __repr__(self) -> str:
        return (f"Sheet('{self.name}', {self.width} x {self.height}, "

                f"{len(self.placements)} placements)")


