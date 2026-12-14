# LLM Studier

"Train" yourself on a study guide like an LLM!

LLM Studier reveals a Markdown document as plain text, one whitespace-delimited word at a time. Markdown syntax remains visible; it is not rendered as HTML.

## Run

Requires Python 3.12 or newer and an interactive terminal. With [uv](https://docs.astral.sh/uv/):

```sh
uv run llm-study path/to/study-guide.md
```

Alternatively, install the project with `pip install .` and run `llm-study path/to/study-guide.md`.

## Controls

- **Space** or **Right**: reveal the next word.
- **Left**: remove the most recently revealed word.
- **Up**: return to the start of the previous physical line.
- **Down**: reveal through the start of the next physical line.
- **q**, **Ctrl-C**, or **Ctrl-D**: quit.

Line navigation follows every newline in the source, including blank lines and Markdown hard breaks. Long documents scroll within a small inline terminal region; the reader does not switch to the alternate screen.
