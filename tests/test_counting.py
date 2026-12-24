from wbc_counting import CELL_TYPES, add_counts, count_cells, empty_counts


def test_empty_counts_has_five_zeroed_types_in_display_order():
    assert list(empty_counts().items()) == [(cell, 0) for cell in CELL_TYPES]
    assert len(CELL_TYPES) == 5


def test_count_cells_counts_each_type():
    counts = count_cells(["Neutrophil", "Neutrophil", "Basophil"])
    assert counts["Neutrophil"] == 2
    assert counts["Basophil"] == 1
    assert sum(counts.values()) == 3


def test_count_cells_ignores_classes_that_are_not_counted():
    assert count_cells(["not a counted class"]) == empty_counts()


def test_add_counts_accumulates_without_changing_its_inputs():
    total = count_cells(["Monocyte"])
    new = count_cells(["Monocyte", "Eosinophil"])
    result = add_counts(total, new)
    assert result["Monocyte"] == 2
    assert result["Eosinophil"] == 1
    assert total == count_cells(["Monocyte"])
    assert new == count_cells(["Monocyte", "Eosinophil"])
