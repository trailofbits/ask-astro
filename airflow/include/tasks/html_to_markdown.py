from markdownify import MarkdownConverter


class ContentMarkdown(MarkdownConverter):
    """Exclude non-visible HTML content from the documents we index."""

    def convert_script(self, *_args: object) -> str:
        return ""

    convert_style = convert_head = convert_script
