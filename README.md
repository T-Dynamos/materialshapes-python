# materialshapes-python
<p align="center">
  <img src="https://firebasestorage.googleapis.com/v0/b/design-spec/o/projects%2Fgoogle-material-3%2Fimages%2Fm0c35amt-1.png?alt=media&token=ab563092-217d-4d71-986d-1b4d87b5ba3e" width="50%">
</p>

A complete Python port of the official Material Design 3 shape system from Android. It includes rounded polygon generation, shape morphing, and smooth transitions based on Google's original Java source.

Uses ThorVG, Cairo or Pillow for 2D graphics rendering, whichever is installed. Can be used with Python GUI libraries. A Kivy widget is already included.

[Material Design Shape System](https://m3.material.io/styles/shape/overview-principles)


## Docs

There is no separate documentation yet.

The examples serve as the documentation and cover all major features.
Check them out to understand usage and integration.

## Install

You can easily install it from pip by executing:
```console
pip3 install materialshapes --upgrade
```

This draws with Pillow. ThorVG and Cairo are faster at large sizes and have smoother edges. To use one of them, install it as an extra:
```console
pip3 install "materialshapes[thorvg]" --upgrade
pip3 install "materialshapes[cairo]" --upgrade
```

`thorvg-python` has wheels for Windows, macOS and Linux. `pycairo` only has them for Windows, everywhere else it needs the Cairo library. On Android, add `thorvg-python` or `pycairo` to the `requirements` in your `buildozer.spec`.

The best one that is installed is used automatically: ThorVG, then Cairo, then Pillow. You can also choose one:
```python
from materialshapes.kivy_widget import MaterialShape
from materialshapes.raster import get_backend

MaterialShape.raster_backend = get_backend("cairo")
```

## Examples


File: `kivy.py`

Run using:
```
python3 -m examples.kivy
```

https://github.com/user-attachments/assets/31c2ae03-9be8-4a34-b95d-b7e7219773b1


File: `loading_indicator.py`

Run using:
```
python3 -m examples.loading_indicator
```


https://github.com/user-attachments/assets/c52553f1-c4f0-4af1-8360-f72acfd78949
