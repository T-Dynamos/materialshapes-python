import os

from PIL import Image

from materialshapes import MaterialShapes
from materialshapes.raster import get_backend
from materialshapes.utils import path_from_rounded_polygon

os.makedirs("shapes_png", exist_ok=True)

spacing = 50
size = 400

material_shapes = MaterialShapes()
backend = get_backend()

for name, shape in material_shapes.all.items():
    mask = backend.mask(
        lambda ctx: path_from_rounded_polygon(ctx, shape),
        size=(size, size),
        offset=(spacing // 2, spacing // 2),
        scale=size - spacing,
    )

    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    image.paste("#402F67", mask=mask)

    output_path = f"shapes_png/{name}.png"
    image.save(output_path)
    print(f"Saved: {output_path}")
