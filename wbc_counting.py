"""Counting logic for the WBC dashboard, kept free of Streamlit so it can be tested."""

from collections.abc import Iterable, Mapping

# Display order used by every table, chart and form in the app.
CELL_TYPES = ("Neutrophil", "Lymphocyte", "Monocyte", "Eosinophil", "Basophil")


def empty_counts() -> dict[str, int]:
    """Return a zero count for each white blood cell type."""
    return dict.fromkeys(CELL_TYPES, 0)


def count_cells(class_names: Iterable[str]) -> dict[str, int]:
    """Count detections per cell type, ignoring classes that are not one of the five."""
    counts = empty_counts()
    for name in class_names:
        if name in counts:
            counts[name] += 1
    return counts


def add_counts(total: Mapping[str, int], new: Mapping[str, int]) -> dict[str, int]:
    """Return the session total with one image's counts added. Inputs are not changed."""
    return {cell: total[cell] + new.get(cell, 0) for cell in total}
