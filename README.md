# wrapdoc

Long lines in markdown notes are hard to review, and webhook payload samples
make it worse: one json blob per line sitting next to paragraphs that never
get rewrapped.

wrapdoc reflows paragraphs to a target width and copies fenced code blocks
through unchanged, so payload samples keep their exact formatting.

## What it does

- wraps each paragraph with textwrap, never splitting a word in half
- leaves fenced code blocks and headings exactly as written
- reads from a file or stdin, writes the result to stdout
- records every run in a small sqlite table, listed with --history

## Usage

```
python -m wrapdoc.cli notes.md --width 88
```

Sample input line:

```
Webhook payloads arrive as one long line of json, which makes review painful.
```

Same paragraph at --width 40:

```
Webhook payloads arrive as one long
line of json, which makes review
painful.
```

Check mode exits 1 when the file would change:

```
python -m wrapdoc.cli notes.md --width 88 --check
```

## Caveats

- indented code blocks are treated as paragraphs, only fences are protected
- tables are not parsed and get rewrapped like plain text
- the history table grows forever, delete the sqlite file when it gets noisy

## Tests

```
python -m unittest discover -s tests
```
