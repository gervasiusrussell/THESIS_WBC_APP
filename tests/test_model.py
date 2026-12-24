from pathlib import Path

import pytest
from PIL import Image
from ultralytics import YOLO

from wbc_counting import CELL_TYPES

WEIGHTS = Path(__file__).parents[1] / "best.pt"


@pytest.fixture(scope="module")
def model():
    return YOLO(WEIGHTS)


def test_model_knows_every_cell_type_the_app_counts(model):
    assert set(CELL_TYPES) <= set(model.names.values())


def test_blank_image_has_no_detections(model):
    blank = Image.new("RGB", (640, 640), "white")
    result = model.predict(blank, conf=0.25, iou=0.45, verbose=False)[0]
    assert len(result.boxes) == 0
