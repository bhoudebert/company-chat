from reportlab.platypus import ListFlowable, Paragraph, Table

from company_chat_owui.pdfs import inline, markdown_to_flowables, render_tree


def test_inline_markup_and_escaping():
    assert inline("**a** & *b* `c`") == '<b>a</b> &amp; <i>b</i> <font face="Courier">c</font>'


def test_blocks_are_recognised():
    md = "# T\n\nPara line one\nline two.\n\n- x\n- y\n\n| A | B |\n| --- | --- |\n| 1 | 2 |\n"
    kinds = [type(f) for f in markdown_to_flowables(md)]
    assert kinds[:3] == [Paragraph, Paragraph, ListFlowable]
    assert Table in kinds


def test_render_tree_writes_a_pdf_per_source(tmp_path):
    (tmp_path / "kb").mkdir()
    (tmp_path / "kb" / "doc.md").write_text("# Doc\n\nHello.\n")
    written = render_tree(tmp_path)
    assert [p.name for p in written] == ["doc.pdf"]
    assert written[0].read_bytes().startswith(b"%PDF")
