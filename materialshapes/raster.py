"""
Raster backends turn a path into an antialiased mask.

`get_backend()` returns the best backend that is installed. Every backend has
the same method:

    mask(draw, size, offset, scale)

It calls `draw` with a context that has the path methods of `cairo.Context`, so
the `path_from_*` functions of `materialshapes.utils` can draw into it (without
`start_angle`). The point (0, 0) of the path is at `offset` pixels and one unit
of the path is `scale` pixels. The result is a Pillow image in "L" mode.
"""

import os

from PIL import Image, ImageDraw


class ThorVG:
    # A canvas is reused when the same size is drawn again. Only the ones that
    # were used last are kept, because each of them holds a whole image.
    MAX_CANVASES = 8

    def __init__(self):
        import thorvg_python

        self._tvg = thorvg_python
        # Raises an `OSError` if the ThorVG library itself is missing.
        threads = int(os.environ.get("MATERIALSHAPES_THORVG_THREADS", 0))
        self._engine = thorvg_python.Engine(threads=threads)
        self._canvases = {}

    def mask(self, draw, size, offset, scale):
        shape = self._tvg.Shape(self._engine)
        draw(_ThorVGPath(shape))
        shape.scale(scale)
        shape.translate(*offset)
        shape.set_fill_color(255, 255, 255, 255)

        canvas = self._canvases.pop(size, None)
        if canvas is None:
            canvas = self._tvg.SwCanvas(self._engine)
            canvas.set_target(*size)
        else:
            canvas.remove()
        self._canvases[size] = canvas
        if len(self._canvases) > self.MAX_CANVASES:
            oldest = next(iter(self._canvases))
            self._canvases.pop(oldest).destroy()

        canvas.add(shape)
        canvas.update()
        canvas.draw(True)
        canvas.sync()
        return Image.frombuffer(
            "RGBA", size, canvas.buffer_arr, "raw", "RGBA", 0, 1
        ).getchannel("A")


class _ThorVGPath:
    def __init__(self, shape):
        self._shape = shape
        self.new_path = shape.reset
        self.move_to = shape.move_to
        self.line_to = shape.line_to
        self.curve_to = shape.cubic_to
        self.close_path = shape.close

    def rectangle(self, x, y, w, h):
        self._shape.append_rect(x, y, w, h, 0, 0, True)


class Cairo:
    def __init__(self):
        import cairo

        self._cairo = cairo

    def mask(self, draw, size, offset, scale):
        surface = self._cairo.ImageSurface(self._cairo.FORMAT_A8, *size)
        ctx = self._cairo.Context(surface)
        ctx.translate(*offset)
        ctx.scale(scale, scale)
        draw(ctx)
        ctx.fill()
        surface.flush()
        return Image.frombuffer(
            "L",
            size,
            surface.get_data(),
            "raw",
            "L",
            surface.get_stride(),
            1,
        )


class Pillow:
    # Pillow does not smooth the edges of a polygon, so the mask is drawn
    # larger and then reduced.
    OVERSAMPLING = 2

    def mask(self, draw, size, offset, scale):
        # Lines per curve. This keeps the lines closer than 0.2 pixels to the
        # curve at any scale.
        path = _PillowPath(max(4, int(scale**0.5)))
        draw(path)

        n = self.OVERSAMPLING
        mask = Image.new("L", (size[0] * n, size[1] * n))
        polygon = ImageDraw.Draw(mask).polygon
        # `polygon` also fills the pixels on the outline itself, so the shape
        # has to be one pixel smaller.
        scale = scale * n - 1
        left, top = offset[0] * n + 0.5, offset[1] * n + 0.5

        for points in path.polygons:
            polygon(
                [(left + x * scale, top + y * scale) for x, y in points],
                fill=255,
            )

        return mask.reduce(n)


class _PillowPath:
    _weights_cache = {}

    def __init__(self, steps):
        if steps not in self._weights_cache:
            self._weights_cache[steps] = [
                (
                    (1 - t) ** 3,
                    3 * (1 - t) ** 2 * t,
                    3 * (1 - t) * t**2,
                    t**3,
                )
                for t in (i / steps for i in range(1, steps + 1))
            ]
        self._weights = self._weights_cache[steps]
        self.new_path()

    def new_path(self):
        self.polygons = []

    def move_to(self, x, y):
        self.polygons.append([(x, y)])

    def line_to(self, x, y):
        self.polygons[-1].append((x, y))

    def curve_to(self, x1, y1, x2, y2, x3, y3):
        points = self.polygons[-1]
        x0, y0 = points[-1]
        points += [
            (
                a * x0 + b * x1 + c * x2 + d * x3,
                a * y0 + b * y1 + c * y2 + d * y3,
            )
            for a, b, c, d in self._weights
        ]

    def close_path(self):
        # `ImageDraw.polygon` always closes the outline.
        pass

    def rectangle(self, x, y, w, h):
        self.polygons.append(
            [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
        )


# The best one is first.
BACKENDS = {"cairo": Cairo, "pillow": Pillow, "thorvg": ThorVG}


def get_backend(name=None):
    """
    Returns the best backend that is installed, or the one with this name:
    "thorvg", "cairo" or "pillow".
    """
    name = name or os.environ.get("MATERIALSHAPES_BACKEND")
    if name:
        return BACKENDS[name.lower()]()

    for backend in BACKENDS.values():
        try:
            return backend()
        except (ImportError, OSError):
            pass
