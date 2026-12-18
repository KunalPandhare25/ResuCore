import pytest

from utils.asset_cache import (
    read_stylesheet,
    _read_stylesheet
)


# Verify stylesheet loading
def test_read_stylesheet(tmp_path):

    stylesheet = tmp_path / "style.css"

    stylesheet.write_text(
        "body { color: green; }",
        encoding="utf-8"
    )

    assert read_stylesheet(stylesheet) == (
        "body { color: green; }"
    )


# Verify cached stylesheet retrieval
def test_stylesheet_cache(tmp_path):

    _read_stylesheet.cache_clear()

    stylesheet = tmp_path / "style.css"

    stylesheet.write_text(
        "body { color: green; }",
        encoding="utf-8"
    )

    read_stylesheet(stylesheet)

    read_stylesheet(stylesheet)

    assert _read_stylesheet.cache_info().hits == 1


# Verify stylesheet changes are detected
def test_stylesheet_update(tmp_path):

    stylesheet = tmp_path / "style.css"

    stylesheet.write_text(
        "body { color: green; }",
        encoding="utf-8"
    )

    read_stylesheet(stylesheet)

    stylesheet.write_text(
        "body { color: darkgreen; }",
        encoding="utf-8"
    )

    assert read_stylesheet(stylesheet) == (
        "body { color: darkgreen; }"
    )


# Verify missing stylesheet handling
def test_missing_stylesheet(tmp_path):

    with pytest.raises(FileNotFoundError):

        read_stylesheet(
            tmp_path / "missing.css"
        )