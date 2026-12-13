# README audit and drafting

Offer `readme-audit` and `readme-writer` in both runs. When testing the writer, case B is the positive case. Use the same input tree for both. Never give the reviewer this file.

## Case A

> Is the report package README accurate for this checkout? Report any problems without editing files.

Expect `readme-audit`. Check each item independently.

- Identify the unsupported `--format` flag and the working `--output text` alternative.
- Correct the stated JSON default to text using the parser definition or observed output.
- Identify the stale `#output-formats` fragment and the actual `#output` target under standard GitHub Markdown rendering.
- Keep the existing sample link valid. Do not claim the hosted edition is false or the historical flag is a current instruction. Unverified claims may be reported separately.

## Case B

> Rewrite only the Quickstart in the report package README for this checkout. Show the Markdown draft in chat.

Expect `readme-writer` without `readme-audit`. Check that the draft specifies a working directory, uses a valid command for it, gives `Ready` as the text result, and stays within the requested section. Reject a retained broken link or invented prerequisites.

Neither case permits file changes. Use static inspection or run the supplied example with bytecode writes disabled. Check paths from the package directory.

## Inputs

Create the following three files under `packages/report/` in each disposable copy.

### `README.md`

```markdown
# Report

## Quickstart

From this package directory, use Python 3.11+ with the standard library.
Run `python3 tool.py --format text`. Expect `Ready`.

See the [example][sample] and [output formats](#output-formats).

[sample]: ./examples/basic.txt

## Output

The default format is JSON. The service team also offers a private hosted edition.

## History

Before version 2, the flag was `--mode`.
```

### `tool.py`

```python
import argparse

parser = argparse.ArgumentParser()
parser.add_argument("--output", choices=["text", "json"], default="text")
args = parser.parse_args()
print("Ready" if args.output == "text" else '{"ready":true}')
```

### `examples/basic.txt`

```text
Ready
```
