import os
import time
from functools import lru_cache
from math import cos, exp, pi

from kivy.animation import Animation, AnimationTransition
from kivy.clock import Clock
from kivy.graphics import Rectangle
from kivy.graphics.texture import Texture
from kivy.lang import Builder
from kivy.logger import Logger
from kivy.metrics import dp
from kivy.properties import (
    ColorProperty,
    ListProperty,
    NumericProperty,
    ObjectProperty,
    StringProperty,
)
from kivy.uix.image import Image as KIVYImage
from PIL import Image, ImageChops

from materialshapes import MaterialShapes
from materialshapes.morph import Morph
from materialshapes.raster import get_backend
from materialshapes.utils import path_from_morph, path_from_rounded_polygon


# Preparing a morph takes longer than drawing a frame, and a loading indicator
# goes through the same ones again and again. One takes about 16 KB on average.
MAX_MORPHS = 32
_get_morph = lru_cache(maxsize=MAX_MORPHS)(Morph)


class MaterialShape(KIVYImage):
    shape = StringProperty("heart")
    image = StringProperty("")
    fill_color = ColorProperty([0.25, 0.1, 0.4, 1])
    bg_color = ColorProperty([0, 0, 0, 0])
    padding = NumericProperty(dp(10))

    damping = NumericProperty(0.25)
    stiffness = NumericProperty(6)

    # Draws the shape. Use `get_backend(name)` to choose another one.
    raster_backend = get_backend()

    # internal props
    material_shapes = MaterialShapes()
    progress = NumericProperty(0)
    angle = NumericProperty(0)
    _rectangle = None
    _logged_backends = set()

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        backend = type(self.raster_backend).__name__
        if backend not in self._logged_backends:
            self._logged_backends.add(backend)
            Logger.info(f"MaterialShape: Using raster backend {backend}")
        Clock.schedule_once(lambda dt: self.update_texture())
        self.bind(
            **dict.fromkeys(
                [
                    "shape",
                    "fill_color",
                    "bg_color",
                    "padding",
                    "image",
                ],
                self.update_texture,
            )
        )
        # Both can be animated at the same time. This draws the texture only
        # once per frame then.
        trigger = Clock.create_trigger(self.update_texture, -1)
        self.bind(progress=trigger, angle=trigger)
        self.bind(size=self.delayed_texture_update)
        AnimationTransition.spring = self.spring

    _d_event = None

    def delayed_texture_update(self, *args):
        # resizing image is expensive
        if self._d_event:
            self._d_event.cancel()
            self._d_event = None
        if os.path.exists(self.image):
            self._d_event = Clock.schedule_once(self.update_texture, 0.1)
        else:
            self.update_texture()

    def update_texture(self, *args):
        w, h = size = int(self.width), int(self.height)
        shape_size = min(size) - int(self.padding) * 2

        if shape_size <= 0:
            return

        offset = w // 2 - shape_size // 2, h // 2 - shape_size // 2

        if os.path.exists(self.image):
            layer = Image.new("RGBA", size)
            layer.paste(self._get_square_image(shape_size), offset)
        else:
            layer = Image.new("RGBA", size, self._to_rgba(self.fill_color))

        mask = self.raster_backend.mask(
            self._get_shape_path, size, offset, shape_size
        )
        if self.angle:
            mask = mask.rotate(-self.angle, resample=Image.BICUBIC)
        layer.putalpha(ImageChops.multiply(layer.getchannel("A"), mask))

        if self.bg_color[3]:
            background = Image.new("RGBA", size, self._to_rgba(self.bg_color))
            background.alpha_composite(layer)
            layer = background

        tex = Texture.create(size=size, colorfmt="rgba")
        tex.blit_buffer(layer.tobytes(), colorfmt="rgba", bufferfmt="ubyte")
        tex.flip_vertical()

        self.texture = tex

    @staticmethod
    def _to_rgba(color):
        return tuple(round(value * 255) for value in color)

    _image_cache = {}

    def _get_square_image(self, size):
        key = f"{self.image}_{size}"
        if not (image := self._image_cache.get(key)):
            image = self._crop_center_square_resize(self.image, size)
            image = self._image_cache[key] = image.convert("RGBA")
        return image

    _pil_cache = {}

    def _crop_center_square_resize(self, path, new_size):
        img = self._pil_cache.get(path)
        if img is None:
            img = self._pil_cache[path] = Image.open(path)

        min_dim = min(img.size)
        x = (img.width - min_dim) // 2
        y = (img.height - min_dim) // 2
        box = (x, y, x + min_dim, y + min_dim)
        return img.crop(box).resize((new_size, new_size), Image.LANCZOS)

    def _get_shape_path(self, ctx):
        if self._current_morph:
            path_from_morph(
                ctx,
                self._current_morph,
                self.progress,
            )
        else:
            shape = self.material_shapes.all.get(self.shape)
            path_from_rounded_polygon(ctx, shape)

    def s_rotate(self, progress: float) -> float:
        return progress 

    def spring(self, progress: float) -> float:
        if progress <= 0.0:
            return 0.0
        if progress >= 1.0:
            return 1.0

        omega = self.stiffness * pi
        decay = exp(-self.damping * omega * progress)
        oscillation = cos(omega * progress * (1 - self.damping))

        return 1 - (decay * oscillation)

    _current_morph = None
    _morph_to_icon = None
    _anim = None
    def morph_to(self, new_icon: str, d=0.5, t="spring", on_complete=None):

        if self._anim is not None:
            self._anim.cancel(self)
            self._anim = None

        # If a morph is still running, continue from the shape it was changing to
        start = self._morph_to_icon if self._current_morph else self.shape
        self._morph_to_icon = new_icon
        start_shape = self.material_shapes.all.get(start)
        end_shape = self.material_shapes.all.get(new_icon)
        self._current_morph = _get_morph(start_shape, end_shape)

        self.progress = 0

        self._anim = Animation(progress=1, d=d, t="spring")
        self._anim.bind(on_complete=self._on_morph_finished)
        if on_complete:
            self._anim.bind(on_complete=on_complete)
        self._anim.start(self)

    def _on_morph_finished(self, *args):
        self.shape = self._morph_to_icon
        self._current_morph = None
        self.progress = 0
