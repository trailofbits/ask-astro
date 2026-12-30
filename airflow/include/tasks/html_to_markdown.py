from markdownify import MarkdownConverter


class ContentMarkdown(MarkdownConverter):
    """Exclude document metadata in addition to scripts and styles."""

    def convert_head(self, el: object, text: str, parent_tags: set[str]) -> str:
        return ""
