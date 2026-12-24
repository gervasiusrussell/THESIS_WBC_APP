"""Clicks through the real Streamlit page, with a fake model so results are predictable."""

import io
import os
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
import streamlit as st
import ultralytics
from PIL import Image
from streamlit.testing.v1 import AppTest

APP = os.environ.get("WBC_APP", str(Path(__file__).parents[1] / "streamlit_app.py"))


class FakeModel:
    """Finds two neutrophils, one basophil and one artifact in every image."""

    names = {0: "Neutrophil", 3: "Basophil", 5: "Artifact"}

    def __init__(self, *args):
        pass

    def predict(self, image, conf, iou):
        detections = [(0, 0.9), (0, 0.8), (3, 0.7), (5, 0.6)]
        boxes = [
            SimpleNamespace(cls=[cls], conf=[score], xyxy=[(0, 0, 10, 10)])
            for cls, score in detections
            if score >= conf
        ]
        return [SimpleNamespace(boxes=boxes, plot=lambda: np.zeros((32, 32, 3), np.uint8))]


@pytest.fixture
def app(monkeypatch):
    monkeypatch.setattr(ultralytics, "YOLO", FakeModel)
    st.cache_resource.clear()
    yield AppTest.from_file(APP, default_timeout=60).run()
    st.cache_resource.clear()


def click(app, text):
    next(button for button in app.button if text in button.label).click()
    app.run()
    assert not app.exception


def upload_and_predict(app):
    png = io.BytesIO()
    Image.new("RGB", (32, 32)).save(png, "PNG")
    app.file_uploader[0].upload("smear.png", png.getvalue(), "image/png")
    app.run()
    click(app, "Jalankan Prediksi")


def test_page_opens_without_errors(app):
    assert not app.exception
    assert app.title[0].value == "Sistem Deteksi dan Klasifikasi Sel Darah Putih"


def test_prediction_counts_only_the_five_cell_types(app):
    upload_and_predict(app)
    assert app.session_state["temp_output"]["counts"] == {
        "Neutrophil": 2, "Lymphocyte": 0, "Monocyte": 0, "Eosinophil": 0, "Basophil": 1,
    }


def test_corrected_counts_are_saved_to_history_and_total(app):
    upload_and_predict(app)
    app.number_input(key="input_Monocyte").set_value(4)
    app.run()
    click(app, "Simpan")
    expected = {"Neutrophil": 2, "Lymphocyte": 0, "Monocyte": 4, "Eosinophil": 0, "Basophil": 1}
    assert app.session_state["aggregate_counts"] == expected
    assert app.session_state["history"] == [{"filename": "smear.png", "counts": expected}]


def test_reset_clears_the_session(app):
    upload_and_predict(app)
    click(app, "Simpan")
    click(app, "Reset")
    assert sum(app.session_state["aggregate_counts"].values()) == 0
    assert app.session_state["history"] == []
