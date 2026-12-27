"""Unit tests for Markdown rendering."""

import benkthomp.markdown as md


class TestRender:
    def test_renders_basic_markdown(self):
        assert "<h1>Title</h1>" in md.render("# Title", "demo")

    def test_escapes_raw_html_and_blocks_javascript_links(self):
        html = md.render(
            "<script>alert(1)</script>\n\n[x](javascript:alert(1))", "demo"
        )
        assert "<script>" not in html
        assert 'href="javascript' not in html

    def test_relative_links_and_images_point_at_github(self):
        html = md.render("[doc](docs/a.md) ![img](./pic.png)", "demo")
        assert 'href="https://github.com/ben-thomp/demo/blob/HEAD/docs/a.md"' in html
        assert (
            'src="https://raw.githubusercontent.com/ben-thomp/demo/HEAD/pic.png"'
            in html
        )

    def test_absolute_and_anchor_links_are_untouched(self):
        html = md.render("[a](https://x.dev) [b](#top)", "demo")
        assert 'href="https://x.dev"' in html
        assert 'href="#top"' in html


class TestRenderInline:
    def test_renders_bold_code_and_links_without_a_paragraph(self):
        html = md.render_inline("**Bold** `code` [doc](docs/a.md)", "demo")
        assert html == (
            "<strong>Bold</strong> <code>code</code> "
            '<a href="https://github.com/ben-thomp/demo/blob/HEAD/docs/a.md">doc</a>'
        )

    def test_block_markers_stay_as_text(self):
        assert md.render_inline("# not a heading", "demo") == "# not a heading"

    def test_escapes_raw_html_and_blocks_javascript_links(self):
        html = md.render_inline("<script>x</script> [x](javascript:x)", "demo")
        assert "<script>" not in html
        assert "href=" not in html
