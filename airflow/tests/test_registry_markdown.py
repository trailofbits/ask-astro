from unittest.mock import patch

import pandas as pd
from include.tasks import chunking_utils
from include.tasks.extract.registry import extract_astro_registry_cell_types


def test_registry_markdown() -> None:
    module = {"providerName": "test", "version": "1", "name": "sample", "searchId": "abc"}
    html = (
        "<head><title>Hidden</title></head><style>Hidden</style><script>Hidden</script>"
        '<p>Read <a href="https://example.org/">docs</a> for <code>run()</code>.</p>'
        "<ul><li>First</li><li>Second</li></ul><pre>print(1)</pre>"
    )
    modules = [{**module, "description": description} for description in (html, "", None)]
    with patch("include.tasks.extract.registry.requests.get") as get:
        get.return_value.json.return_value = {"totalCount": len(modules), "modules": modules}
        (frame,) = extract_astro_registry_cell_types()

    assert list(frame.columns) == ["docSource", "sha", "content", "docLink"]
    content = frame["content"].tolist()
    assert "Read [docs](https://example.org/) for `run()`." in content[0]
    assert "First" in content[0] and "Second" in content[0]
    assert "print(1)" in content[0]
    assert "Hidden" not in content[0]
    assert all(text.endswith("No Description") for text in content[1:])


def test_html_chunks_keep_visible_text_without_link_targets() -> None:
    html = '<p><a href="https://example.org/">Read docs</a><img src="photo.png"></p>'
    frame = pd.DataFrame({"content": [html, "<script>Hidden</script>"], "sha": ["first", "second"]})
    with patch.object(chunking_utils.tiktoken, "get_encoding") as encoding:
        encoding.return_value.encode.side_effect = lambda text, **kwargs: list(text)
        result = chunking_utils.split_html([frame])

    assert result["sha"].tolist() == ["first"]
    assert result["content"].str.strip().tolist() == ["Read docs"]


def test_blank_html_chunks_preserve_the_output_schema() -> None:
    empty = pd.DataFrame({"content": ["", "   ", None], "sha": ["a", "b", "c"]})
    valid = pd.DataFrame({"content": ["<p>Read docs</p>"], "sha": ["d"]})
    with patch.object(chunking_utils.tiktoken, "get_encoding") as encoding:
        encoding.return_value.encode.side_effect = lambda text, **kwargs: list(text)
        result = chunking_utils.split_html([empty, valid])
        blank = chunking_utils.split_html([empty])
        missing = chunking_utils.split_html([pd.DataFrame({"content": [float("nan")]})])

    assert result["sha"].tolist() == ["d"]
    assert blank.empty
    assert missing.empty
    assert list(blank.columns) == list(empty.columns)
