"""Render one UTF-8 JSON report from stdin as a self-contained HTML file."""

import argparse
import json
import math
import sys
import tempfile
from html import escape
from pathlib import Path
from string import Template
from typing import Any

TEMPLATE = Path(__file__).resolve().parents[1] / "assets" / "report.html"


def unique(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate JSON field")
    return result


def items(value: object, field: str) -> list[Any]:
    if not isinstance(value, list) or not value:
        raise ValueError(f"{field} must be a nonempty array")
    return value


def text(value: object) -> str:
    if isinstance(value, str) and value.strip():
        return escape(value)
    raise ValueError("expected nonempty text")


def cell(value: object) -> str:
    if type(value) is int or (type(value) is float and math.isfinite(value)):
        return str(value)
    return text(value)


def marked(item: dict[str, Any], label: str) -> str:
    if "status" not in item:
        return label
    status = item["status"]
    if status not in ("success", "warning", "error", "info"):
        raise ValueError("status must be success, warning, error or info")
    return f'<span data-status="{status}">{label}</span>'


def table_cell(value: object) -> str:
    if isinstance(value, dict):
        return marked(value, cell(value["value"]))
    return cell(value)


def chart(block: dict[str, Any]) -> str:
    labels = [text(label) for label in items(block["labels"], "labels")]
    series = items(block["series"], "series")
    maximum = 0.0
    for entry in series:
        values = items(entry["values"], "values")
        if len(values) != len(labels):
            raise ValueError("one value per chart label required")
        for value in values:
            if type(value) not in (float, int) or not math.isfinite(value) or value < 0:
                raise ValueError("chart values must be finite nonnegative numbers")
            maximum = max(maximum, value)

    limit = block.get("max", maximum or 1)
    if type(limit) not in (float, int) or not math.isfinite(limit) or limit <= 0 or limit < maximum:
        raise ValueError("invalid chart maximum")

    groups = []
    for index, label in enumerate(labels):
        bars = []
        for entry in series:
            value = entry["values"][index]
            width = value / limit * 100
            bars.append(f'<div class="bar"><span>{text(entry["name"])}</span>'
                        f'<i aria-hidden="true"><b style="width:{width:.4f}%"></b></i>'
                        f'<strong>{value}</strong></div>')
        groups.append(f'<div class="group"><h3>{label}</h3><div>{"".join(bars)}</div></div>')
    return '<div class="chart">' + "".join(groups) + '</div>'


def table(block: dict[str, Any]) -> str:
    columns = items(block["columns"], "columns")
    header = "".join(f'<th scope="col"><button>{text(c)}</button></th>' for c in columns)
    rows = []
    for row in items(block["rows"], "rows"):
        if len(items(row, "row")) != len(columns):
            raise ValueError("row width must match column count")
        rows.append("<tr>" + "".join(f"<td>{table_cell(v)}</td>" for v in row) + "</tr>")
    return (f'<div class="scroll"><table><thead><tr>{header}</tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div>')


def blocks(data: object) -> str:
    result = []
    for block in items(data, "blocks"):
        kind = block["type"]
        if kind == "text":
            result.append(f'<p>{text(block["text"])}</p>')
        elif kind == "code":
            result.append(f'<pre><code>{text(block["text"])}</code></pre>')
        elif kind == "finding":
            title = marked(block, text(block["title"]))
            result.append(f'<aside><h3>{title}</h3><p>{text(block["text"])}</p></aside>')
        elif kind == "details":
            result.append(f'<details><summary>{text(block["title"])}</summary>{blocks(block["blocks"])}</details>')
        elif kind == "table":
            result.append(table(block))
        elif kind == "bar-chart":
            result.append(chart(block))
        elif kind == "metrics":
            metrics = []
            for item in items(block["items"], "metrics"):
                delta = f'<small>{cell(item["delta"])}</small>' if "delta" in item else ""
                label = marked(item, text(item["label"]))
                metrics.append(f'<div><dt>{label}</dt><dd>{cell(item["value"])}{delta}</dd></div>')
            result.append('<dl>' + "".join(metrics) + '</dl>')
        else:
            raise ValueError("unknown block type")
    return "".join(result)


def render(data: dict[str, Any]) -> str:
    sections = []
    for number, section in enumerate(items(data["sections"], "sections"), 1):
        sections.append(f'<section><h2><span>{number:02}</span>{text(section["title"])}</h2>'
                        f'{blocks(section["blocks"])}</section>')
    return Template(TEMPLATE.read_text(encoding="utf-8")).substitute(
        lang=text(data.get("lang", "en")), title=text(data["title"]), summary=text(data["summary"]),
        label=text(data.get("label", "Portable Skills")), sections="".join(sections),
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("output", nargs="?", type=Path, help="new .html file (default: private temporary file)")
    args = parser.parse_args()
    try:
        page = render(json.loads(sys.stdin.buffer.read().decode("utf-8"), object_pairs_hook=unique))
        content = page.encode("utf-8")
        path = args.output or Path(tempfile.mkdtemp(prefix="report-")) / "report.html"
        if path.suffix.lower() != ".html":
            raise ValueError("expected an .html path")
        with path.open("xb") as output:
            output.write(content)
        print(path.resolve())
    except (OSError, KeyError, TypeError, ValueError, OverflowError, RecursionError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
