
import pytest

from chunking import split_text


@pytest.mark.parametrize(
    "invalid_text",
    [
        "",
        "   ",
        "\n\t",
        None,
        123,
        [],
    ],
)
def test_split_text_rejects_invalid_input(invalid_text):
    with pytest.raises(ValueError):
        split_text(invalid_text)


def test_split_text_returns_chunks_for_normal_text():
    text = (
        "Java backend development. "
        "Python programming. "
        "Database management."
    )

    chunks = split_text(text)

    assert len(chunks) == 1
    assert chunks[0] == text


def test_split_text_splits_long_text():
    text = "Java backend development. " * 100

    chunks = split_text(text)

    assert len(chunks) > 1


def test_split_text_respects_chunk_size():
    text = "A" * 1500

    chunks = split_text(text)

    assert len(chunks) > 1
    assert all(len(chunk) <= 500 for chunk in chunks)


def test_split_text_preserves_document_content():
    text = (
        "Skills: Java and Python.\n\n"
        "Projects: Student Management System.\n\n"
        "Goal: Become a Backend Developer."
    )

    chunks = split_text(text)
    combined_text = " ".join(chunks)

    assert "Skills: Java and Python." in combined_text
    assert "Student Management System." in combined_text
    assert "Backend Developer." in combined_text
