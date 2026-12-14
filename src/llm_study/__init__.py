"""Read a Markdown document incrementally in the terminal."""

import argparse
from bisect import bisect_right
from pathlib import Path
import re

from prompt_toolkit.application import Application
from prompt_toolkit.data_structures import Point
from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.layout import HSplit, Layout, Window
from prompt_toolkit.layout.controls import FormattedTextControl
from prompt_toolkit.layout.dimension import Dimension


class Reader:
    """Track a character position, with word and physical-line navigation."""

    def __init__(self, text: str) -> None:
        self.text = text
        self.position = 0
        self.word_ends = [match.end() for match in re.finditer(r"\S+", text)]
        self.line_starts = [0] + [match.end() for match in re.finditer(r"\n", text)]

    def next_word(self) -> None:
        index = bisect_right(self.word_ends, self.position)
        if index < len(self.word_ends):
            self.position = self.word_ends[index]
            if index == len(self.word_ends) - 1:
                self.position = len(self.text)
        else:
            self.position = len(self.text)

    def previous_word(self) -> None:
        count = bisect_right(self.word_ends, self.position)
        self.position = self.word_ends[count - 2] if count >= 2 else 0

    def previous_line(self) -> None:
        index = bisect_right(self.line_starts, self.position) - 1
        self.position = self.line_starts[max(0, index - 1)]

    def next_line(self) -> None:
        index = bisect_right(self.line_starts, self.position)
        self.position = self.line_starts[index] if index < len(self.line_starts) else len(self.text)


def run_reader(text: str) -> None:
    reader = Reader(text)
    keys = KeyBindings()

    @keys.add(" ")
    @keys.add("right")
    def next_word(event):
        reader.next_word()

    @keys.add("left")
    def previous_word(event):
        reader.previous_word()

    @keys.add("up")
    def previous_line(event):
        reader.previous_line()

    @keys.add("down")
    def next_line(event):
        reader.next_line()

    @keys.add("q")
    @keys.add("c-c")
    @keys.add("c-d")
    def quit_reader(event):
        event.app.exit()

    def cursor_position() -> Point:
        visible = reader.text[:reader.position]
        return Point(x=len(visible.rsplit("\n", 1)[-1]), y=visible.count("\n"))

    content = FormattedTextControl(
        text=lambda: reader.text[:reader.position],
        focusable=True,
        get_cursor_position=cursor_position,
    )
    layout = Layout(HSplit([
        Window(FormattedTextControl("Space/→: next  ←: back  ↑/↓: line  q: quit"), height=1),
        Window(content, height=Dimension(min=1, max=10), wrap_lines=True),
    ]), focused_element=content)
    Application(layout=layout, key_bindings=keys, full_screen=False).run()


def main() -> None:
    parser = argparse.ArgumentParser(
        description='"Train" yourself on a study guide like an LLM!'
    )
    parser.add_argument("document", type=Path, help="Markdown document to study")
    args = parser.parse_args()
    try:
        text = args.document.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        parser.exit(1, f"{parser.prog}: {exc}\n")
    run_reader(text)
