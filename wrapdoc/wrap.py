"""Paragraph wrapping that leaves code blocks alone."""

import textwrap
from dataclasses import dataclass

FENCE = '```'


@dataclass
class Block:
    kind: str
    lines: list[str]


def split_blocks(text):
    blocks = []
    current = []
    in_fence = False
    for raw in text.splitlines():
        stripped = raw.strip()
        if stripped.startswith(FENCE):
            if in_fence:
                current.append(raw)
                blocks.append(Block('code', current))
                current = []
                in_fence = False
            else:
                if current:
                    blocks.append(Block('paragraph', current))
                current = [raw]
                in_fence = True
            continue
        if in_fence:
            current.append(raw)
            continue
        if not stripped:
            if current:
                blocks.append(Block('paragraph', current))
                current = []
            blocks.append(Block('blank', []))
            continue
        if stripped.startswith('#'):
            if current:
                blocks.append(Block('paragraph', current))
                current = []
            blocks.append(Block('heading', [raw]))
            continue
        current.append(raw)
    if current:
        blocks.append(Block('code' if in_fence else 'paragraph', current))
    return blocks


def wrap_block(lines, width):
    joined = ' '.join(line.strip() for line in lines if line.strip())
    if not joined:
        return []
    return textwrap.wrap(joined, width=width, break_long_words=False, break_on_hyphens=False)


def wrap_document(text, width=88):
    out = []
    for block in split_blocks(text):
        if block.kind == 'blank':
            out.append('')
        elif block.kind in ('code', 'heading'):
            out.extend(block.lines)
        else:
            out.extend(wrap_block(block.lines, width))
    return '\n'.join(out).rstrip() + '\n'


def summarize(text, width=88):
    blocks = split_blocks(text)
    wrapped = wrap_document(text, width)
    return {
        'paragraphs': sum(1 for b in blocks if b.kind == 'paragraph'),
        'code_blocks': sum(1 for b in blocks if b.kind == 'code'),
        'input_lines': len(text.splitlines()),
        'output_lines': len(wrapped.splitlines()),
    }
