"""DXF generation tools using ezdxf.

Generates professional CAD drawings conforming to GB/T 50104 standards:
- Floor plans with dimension chains, room labels, area calculations
- Elevations with hatch patterns and height markers
- Sections with structural annotations

Layer convention (GB/T 50104):
  - 墙体 (walls)         — color 7 (white/black)
  - 门窗 (doors/windows) — color 4 (cyan)
  - 标注 (dimensions)    — color 3 (green)
  - 轴线 (grid axes)     — color 1 (red)
  - 文字 (text)          — color 7
  - 填充 (hatches)       — color 8 (gray)
  - 家具 (furniture)     — color 5 (blue)
  - 楼梯 (stairs)        — color 6 (magenta)
"""

from __future__ import annotations

import ezdxf
from ezdxf import units, colors
from ezdxf.enums import TextEntityAlignment


# Layer definitions per GB/T 50104
LAYERS = {
    "墙体": {"color": 7, "linetype": "CONTINUOUS", "lineweight": 50},
    "门窗": {"color": 4, "linetype": "CONTINUOUS", "lineweight": 30},
    "标注": {"color": 3, "linetype": "CONTINUOUS", "lineweight": 18},
    "轴线": {"color": 1, "linetype": "CENTER", "lineweight": 13},
    "文字": {"color": 7, "linetype": "CONTINUOUS", "lineweight": 18},
    "填充": {"color": 8, "linetype": "CONTINUOUS", "lineweight": 13},
    "家具": {"color": 5, "linetype": "CONTINUOUS", "lineweight": 25},
    "楼梯": {"color": 6, "linetype": "CONTINUOUS", "lineweight": 30},
    "柱网": {"color": 2, "linetype": "CONTINUOUS", "lineweight": 30},
}

TEXT_STYLE = {"font": "仿宋", "width_factor": 0.7}
DIM_STYLE_NAME = "ARCH_DIM"


def _setup_document(filepath: str) -> ezdxf.document.Drawing:
    """Create a new DXF document with standard layers and styles."""
    doc = ezdxf.new(dxfversion="R2010")
    doc.units = units.MM

    for name, props in LAYERS.items():
        layer = doc.layers.add(name)
        layer.color = props["color"]
        layer.linetype = props["linetype"]
        if hasattr(layer, "lineweight"):
            layer.lineweight = props["lineweight"]

    style = doc.styles.add("ARCH_TEXT", font=TEXT_STYLE["font"])
    style.dxf.width = TEXT_STYLE["width_factor"]

    dimstyle = doc.dimstyles.add(DIM_STYLE_NAME)
    dimstyle.dxf.dimtxt = 3.5
    dimstyle.dxf.dimexo = 2.0

    return doc


def _draw_column_grid(msp, width: float, depth: float,
                      grid_x: float = 8000, grid_y: float = 8000):
    """Draw column grid with axis labels (A, B, C... / 1, 2, 3...)."""
    x_count = int(width / grid_x) + 2
    y_count = int(depth / grid_y) + 2

    for i in range(x_count):
        x = i * grid_x
        msp.add_line((x, 0), (x, y_count * grid_y),
                     dxfattribs={"layer": "轴线"})
        if i > 0:
            label = msp.add_text(str(i), dxfattribs={
                "layer": "文字", "height": 400,
                "style": "ARCH_TEXT",
            })
            label.set_placement((x, -800), align=TextEntityAlignment.CENTER)

    for j in range(y_count):
        y = j * grid_y
        msp.add_line((0, y), (x_count * grid_x, y),
                     dxfattribs={"layer": "轴线"})
        if j > 0:
            label = msp.add_text(chr(64 + j), dxfattribs={
                "layer": "文字", "height": 400,
                "style": "ARCH_TEXT",
            })
            label.set_placement((-800, y), align=TextEntityAlignment.CENTER)


def _draw_walls(msp, width: float, depth: float,
                wall_thickness: float = 240):
    """Draw exterior and interior walls."""
    exterior = [
        (0, 0), (width, 0), (width, depth), (0, depth), (0, 0),
    ]
    msp.add_lwpolyline(exterior, dxfattribs={
        "layer": "墙体", "const_width": wall_thickness,
    })

    mid = width / 2
    msp.add_lwpolyline([(mid, 0), (mid, depth / 2)],
                       dxfattribs={"layer": "墙体", "const_width": 120})
    msp.add_lwpolyline([(mid, depth / 2), (mid, depth)],
                       dxfattribs={"layer": "墙体", "const_width": 120})
    msp.add_lwpolyline([(0, depth / 2), (width, depth / 2)],
                       dxfattribs={"layer": "墙体", "const_width": 120})


def _draw_doors(msp, positions: list[tuple[float, float, float]]):
    """Draw door openings and swing arcs."""
    for x, y, rotation in positions:
        door_width = 900
        panel = msp.add_lwpolyline(
            [(x, y), (x + door_width, y)],
            dxfattribs={"layer": "门窗", "const_width": 50},
        )
        arc_center = (x, y)
        msp.add_arc(
            center=arc_center, radius=door_width,
            start_angle=0, end_angle=90,
            dxfattribs={"layer": "门窗"},
        )


def _draw_windows(msp, positions: list[tuple[float, float, float]]):
    """Draw window openings in walls."""
    for x, y, width in positions:
        wall_thick = 240
        msp.add_lwpolyline(
            [(x, y), (x + width, y)],
            dxfattribs={"layer": "门窗", "const_width": wall_thick},
        )
        msp.add_lwpolyline(
            [(x, y - wall_thick / 2), (x + width, y - wall_thick / 2)],
            dxfattribs={"layer": "门窗", "const_width": wall_thick / 3},
        )
        msp.add_lwpolyline(
            [(x, y + wall_thick / 2), (x + width, y + wall_thick / 2)],
            dxfattribs={"layer": "门窗", "const_width": wall_thick / 3},
        )


def _draw_dimensions(msp, width: float, depth: float):
    """Draw exterior dimension chains."""
    offset = 1000

    for i, dim_value in enumerate([width, depth]):
        if i == 0:
            points = [(0, -offset), (dim_value, -offset)]
        else:
            points = [(-offset, 0), (-offset, dim_value)]

        msp.add_linear_dim(
            base=points[0], p1=points[0], p2=points[1],
            location=(points[1][0] if i == 0 else points[0][0],
                       points[1][1] - 600),
            dxfattribs={"layer": "标注"},
            dimstyle=DIM_STYLE_NAME,
        )


def _draw_room_labels(msp, rooms: list[dict]):
    """Place room name and area labels."""
    for room in rooms:
        x, y = room.get("center", (0, 0))
        name = room.get("name", "房间")
        area = room.get("area_m2", 0)

        label = msp.add_text(name, dxfattribs={
            "layer": "文字", "height": 350, "style": "ARCH_TEXT",
        })
        label.set_placement((x, y + 200), align=TextEntityAlignment.CENTER)

        area_label = msp.add_text(f"{area}㎡", dxfattribs={
            "layer": "文字", "height": 250, "style": "ARCH_TEXT",
        })
        area_label.set_placement((x, y - 200), align=TextEntityAlignment.CENTER)


def _draw_stairs(msp, x: float, y: float, length: float = 4000,
                 width: float = 2000, steps: int = 20):
    """Draw staircase with steps and direction arrow."""
    step_depth = length / (steps / 2)

    msp.add_lwpolyline(
        [(x, y), (x + length, y), (x + length, y + width), (x, y + width), (x, y)],
        dxfattribs={"layer": "楼梯", "const_width": 30},
    )

    for i in range(steps // 2):
        sx = x + i * step_depth
        msp.add_line((sx, y), (sx, y + width / 2),
                     dxfattribs={"layer": "楼梯"})
        msp.add_line((sx, y + width / 2), (sx, y + width),
                     dxfattribs={"layer": "楼梯"})


def _draw_title_block(msp, width: float, depth: float,
                      project_name: str = "建筑平面图",
                      scale: str = "1:100"):
    """Draw title block at bottom-right of drawing."""
    tb_x = width + 2000
    tb_y = 0

    msp.add_lwpolyline(
        [(tb_x, tb_y), (tb_x + 8000, tb_y),
         (tb_x + 8000, tb_y + 3000), (tb_x, tb_y + 3000), (tb_x, tb_y)],
        dxfattribs={"layer": "文字"},
    )

    title = msp.add_text(project_name, dxfattribs={
        "layer": "文字", "height": 500, "style": "ARCH_TEXT",
    })
    title.set_placement((tb_x + 4000, tb_y + 2000),
                        align=TextEntityAlignment.CENTER)

    scale_text = msp.add_text(f"比例 {scale}", dxfattribs={
        "layer": "文字", "height": 350, "style": "ARCH_TEXT",
    })
    scale_text.set_placement((tb_x + 4000, tb_y + 800),
                             align=TextEntityAlignment.CENTER)


def generate_floor_plan(filepath: str, params: dict) -> str:
    """Generate a complete architectural floor plan DXF.

    Args:
        filepath: Output file path (.dxf)
        params: Design parameters with keys:
            - width, depth: Building dimensions in mm
            - wall_thickness: Wall thickness in mm (default 240)
            - rooms: List of room dicts with name, center, area_m2
            - doors: List of (x, y, rotation) tuples
            - windows: List of (x, y, width) tuples
            - project_name: Title block project name
            - stairs_position: (x, y) for staircase location
    """
    doc = _setup_document(filepath)
    msp = doc.modelspace()

    width = params.get("width", 24000)
    depth = params.get("depth", 16000)
    wall_thickness = params.get("wall_thickness", 240)
    rooms = params.get("rooms", [
        {"name": "门厅", "center": (4000, 2000), "area_m2": 32},
        {"name": "大厅", "center": (12000, 6000), "area_m2": 96},
        {"name": "包厢A", "center": (4000, 8000), "area_m2": 24},
        {"name": "包厢B", "center": (12000, 10000), "area_m2": 24},
        {"name": "卫生间", "center": (20000, 2000), "area_m2": 16},
        {"name": "厨房", "center": (20000, 8000), "area_m2": 32},
    ])
    doors = params.get("doors", [
        (5000, 0, 0), (19000, 0, 0),
        (12000, 8000, 90), (4000, 8000, 90),
    ])
    windows = params.get("windows", [
        (3000, 0, 2000), (15000, 0, 2400),
        (width, 4000, 2000), (width, 10000, 2000),
    ])
    stairs_pos = params.get("stairs_position", (16000, 4000))
    project_name = params.get("project_name", "建筑一层平面图")

    _draw_column_grid(msp, width, depth)
    _draw_walls(msp, width, depth, wall_thickness)
    _draw_doors(msp, doors)
    _draw_windows(msp, windows)
    _draw_dimensions(msp, width, depth)
    _draw_room_labels(msp, rooms)
    _draw_stairs(msp, stairs_pos[0], stairs_pos[1])
    _draw_title_block(msp, width, depth, project_name)

    doc.saveas(filepath)
    return filepath


def generate_elevation(filepath: str, params: dict) -> str:
    """Generate a building elevation DXF.

    Args:
        filepath: Output file path (.dxf)
        params: Design parameters with keys:
            - width, height: Building dimensions in mm
            - floors: Number of floors
            - floor_height: Height per floor in mm
            - windows: List of window positions
            - materials: List of material hatch specifications
            - project_name: Title block name
    """
    doc = _setup_document(filepath)
    msp = doc.modelspace()

    width = params.get("width", 24000)
    floors = params.get("floors", 3)
    floor_height = params.get("floor_height", 4000)
    total_height = floors * floor_height
    project_name = params.get("project_name", "建筑立面图")

    # Building outline
    msp.add_lwpolyline(
        [(0, 0), (width, 0), (width, total_height), (0, total_height), (0, 0)],
        dxfattribs={"layer": "墙体", "const_width": 50},
    )

    # Floor lines
    for f in range(1, floors):
        y = f * floor_height
        msp.add_line((0, y), (width, y),
                     dxfattribs={"layer": "标注"})

    # Ground line
    msp.add_lwpolyline(
        [(-2000, 0), (width + 2000, 0)],
        dxfattribs={"layer": "墙体", "const_width": 100},
    )

    # Height markers
    for f in range(floors + 1):
        y = f * floor_height
        label = msp.add_text(f"{y / 1000:.1f}m", dxfattribs={
            "layer": "文字", "height": 350, "style": "ARCH_TEXT",
        })
        label.set_placement((width + 500, y), align=TextEntityAlignment.LEFT)

    # Windows on elevation
    win_width = 1800
    win_height = 2000
    win_sill = 900
    for f in range(floors):
        y_base = f * floor_height
        for i in range(3):
            x = 3000 + i * 6000
            # Window frame
            msp.add_lwpolyline(
                [(x, y_base + win_sill), (x + win_width, y_base + win_sill),
                 (x + win_width, y_base + win_sill + win_height),
                 (x, y_base + win_sill + win_height),
                 (x, y_base + win_sill)],
                dxfattribs={"layer": "门窗", "const_width": 20},
            )
            # Window mullion
            mid_x = x + win_width / 2
            msp.add_line(
                (mid_x, y_base + win_sill),
                (mid_x, y_base + win_sill + win_height),
                dxfattribs={"layer": "门窗"},
            )

    _draw_title_block(msp, width, total_height, project_name)
    doc.saveas(filepath)
    return filepath


def generate_section(filepath: str, params: dict) -> str:
    """Generate a building section DXF.

    Args:
        filepath: Output file path (.dxf)
        params: Design parameters with keys:
            - width, depth: Building dimensions
            - floors, floor_height: Floor configuration
            - foundation_depth: Foundation depth below grade
            - slab_thickness: Floor slab thickness
            - project_name: Title block name
    """
    doc = _setup_document(filepath)
    msp = doc.modelspace()

    width = params.get("width", 24000)
    floors = params.get("floors", 3)
    floor_height = params.get("floor_height", 4000)
    total_height = floors * floor_height
    foundation_depth = params.get("foundation_depth", 2000)
    slab_thickness = params.get("slab_thickness", 200)
    project_name = params.get("project_name", "建筑剖面图")

    # Ground line
    msp.add_lwpolyline(
        [(-2000, 0), (width + 2000, 0)],
        dxfattribs={"layer": "墙体", "const_width": 80},
    )

    # Foundation
    msp.add_lwpolyline(
        [(0, -foundation_depth), (width, -foundation_depth),
         (width, 0), (0, 0), (0, -foundation_depth)],
        dxfattribs={"layer": "填充"},
    )

    # Foundation hatch label
    label = msp.add_text("基础垫层", dxfattribs={
        "layer": "文字", "height": 300, "style": "ARCH_TEXT",
    })
    label.set_placement((width / 2, -foundation_depth / 2),
                        align=TextEntityAlignment.CENTER)

    # Structural columns
    column_width = 400
    for i in range(5):
        x = i * (width / 4)
        msp.add_lwpolyline(
            [(x - column_width / 2, -foundation_depth),
             (x + column_width / 2, -foundation_depth),
             (x + column_width / 2, total_height),
             (x - column_width / 2, total_height),
             (x - column_width / 2, -foundation_depth)],
            dxfattribs={"layer": "柱网", "const_width": 30},
        )

    # Floor slabs
    for f in range(1, floors + 1):
        y = f * floor_height
        msp.add_lwpolyline(
            [(0, y - slab_thickness), (width, y - slab_thickness)],
            dxfattribs={"layer": "填充", "const_width": slab_thickness},
        )

    # Roof
    msp.add_lwpolyline(
        [(0, total_height), (width, total_height)],
        dxfattribs={"layer": "墙体", "const_width": 100},
    )

    # Floor labels
    floor_names = ["一层", "二层", "三层", "屋面"]
    for f, name in enumerate(floor_names):
        y = (f + 1) * floor_height
        lbl = msp.add_text(name, dxfattribs={
            "layer": "文字", "height": 350, "style": "ARCH_TEXT",
        })
        lbl.set_placement((width + 600, y), align=TextEntityAlignment.LEFT)

    _draw_title_block(msp, width, total_height, project_name)
    doc.saveas(filepath)
    return filepath
