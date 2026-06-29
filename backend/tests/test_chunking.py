from app.rag.chunking import chunk_text


def test_chunk_text_overlaps() -> None:
    chunks = chunk_text(" ".join(str(index) for index in range(300)), chunk_size=80, overlap=20)
    assert len(chunks) > 1
    assert chunks[0][-20:] in chunks[1]


def test_chunk_text_ignores_empty_content() -> None:
    assert chunk_text(" \n\t ") == []

