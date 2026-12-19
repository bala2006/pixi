from pixi import Pixi, Pixi2
from pixel2.model import Pixel2


def test_pixi_keeps_checkpoint_class_identity():
    assert Pixi is Pixi2 is Pixel2
