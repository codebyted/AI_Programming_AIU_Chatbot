import app


def test_split_into_chunks_covers_all_text():
    text = "abcdefghij" * 25  # 250 characters

    chunks = app.split_into_chunks(text, chunk_size=100)

    assert [len(c) for c in chunks] == [100, 100, 50]
    assert "".join(chunks) == text


def test_search_index_ranks_chunks_by_matching_words():
    index = [
        ("handbook.pdf", "Library opening hours are listed here."),
        ("handbook.pdf", "Students must follow the dress code during exams."),
        ("rules.pdf", "The dress code applies to all students."),
    ]

    results = app.search_index("What is the dress code for students?", index)

    assert results[0][1].startswith("Students must follow the dress code")
    assert all("dress code" in chunk for _, chunk in results)


def test_search_index_ignores_short_or_empty_queries():
    index = [("a.pdf", "some text")]
    assert app.search_index("", index) == []
    assert app.search_index("is a", index) == []
    assert app.search_index("what is the", index) == []


def test_search_index_ignores_punctuation():
    index = [("a.pdf", "Rules for students living on campus.")]
    assert app.search_index("students?", index) == [("a.pdf", index[0][1])]


def test_generate_answer_falls_back_to_pdf_text_when_llm_fails(monkeypatch):
    def broken_llm(question, context):
        raise ConnectionError("Ollama is not running")

    monkeypatch.setattr(app, "call_ollama_llm", broken_llm)
    index = [("handbook.pdf", "The library opens at 8am on weekdays.")]

    answer = app.generate_answer("When does the library open?", index, use_llm=True)

    assert "handbook.pdf" in answer
    assert "8am" in answer


def test_bundled_handbook_is_in_the_pdf_folder():
    pdfs = [p for p in app.os.listdir(app.PDF_FOLDER) if p.lower().endswith(".pdf")]
    assert pdfs, "data/PDF should contain the AIU handbook"
