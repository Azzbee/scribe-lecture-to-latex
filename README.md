# Scribe

Scribe is a command-line tool that converts photographs or scans of handwritten lecture notes into complete, compilable LaTeX documents. It sends images to Anthropic's Claude vision API, receives a streaming response, extracts the LaTeX code block from the response, validates the result, and writes it to disk.

---

## How It Works

1. All image files in the given directory are discovered, sorted alphabetically by filename, validated with Pillow, and converted to PNG base64 strings.
2. Images that exceed 20 MB (measured after PNG-encoding) are proportionally resized using Lanczos resampling before encoding. RGBA images are composited onto a white background and converted to RGB.
3. A single API request is built containing optional metadata (course, teacher, date) followed by all base64-encoded images as `image` content blocks.
4. The request is sent to `claude-3-5-sonnet-20241022` with `max_tokens=16000` using the streaming messages API. Streaming progress is printed to stderr as a dot every 100 characters received.
5. The full response text is searched for a fenced code block tagged ` ```latex `, then ` ```tex `, then ` ``` ` (untagged). The first match whose content includes `\begin{document}` is accepted.
6. The extracted code is checked for the three required structural elements: `\documentclass`, `\begin{document}`, and `\end{document}`. Missing elements produce a warning on stderr and cause a `ValueError`.
7. The validated LaTeX code is written to the output file in either write or append mode.

Rate limit errors and generic API errors are retried up to three times with exponential backoff (2 s, 4 s, 8 s).

---

## Requirements

- Python 3.8 or later
- An Anthropic API key with access to Claude

---

## Installation

Clone the repository and install into a virtual environment:

```bash
git clone <repository-url>
cd Scribe-Lecture-to-LaTeX
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -e .
```

The `pip install -e .` command installs the `scribe` console script and the following dependencies declared in `pyproject.toml`:

| Package | Minimum version |
|---|---|
| anthropic | 0.40.0 |
| click | 8.0.0 |
| pillow | 10.0.0 |
| pillow-heif | 0.13.0 |

`pillow-heif` enables HEIC/HEIF support. If it is not importable at runtime, Scribe prints a warning to stderr and silently skips any `.heic` or `.heif` files instead of failing.

---

## Environment Variables

| Variable | Required | Description |
|---|---|---|
| `ANTHROPIC_API_KEY` | Yes | Anthropic API key. Obtained from https://console.anthropic.com/. Scribe reads this from the environment at startup and exits with an error message if it is absent. |

---

## Configuration File

Scribe reads `~/.scriberc` on every invocation. The file uses a simple `key = value` format. Lines beginning with `#` and blank lines are ignored. Values may optionally be wrapped in single or double quotes.

```
# ~/.scriberc

# Default output file path
output = "notes.tex"

# Default course name applied when --course is not passed
course = "My Course"

# Default teacher name applied when --teacher is not passed
teacher = "Professor Name"
```

Supported keys:

| Key | CLI equivalent | Description |
|---|---|---|
| `output` | `--output` | Default output file path. Falls back to `notes.tex` if neither the config key nor the flag is provided. |
| `course` | `--course` | Course name embedded in the metadata block sent to Claude. |
| `teacher` | `--teacher` | Teacher name embedded in the metadata block sent to Claude. |

CLI flags always take precedence over config file values. The `--date` option has no config file equivalent and must be supplied on the command line each time.

An example configuration file is provided at `.scriberc.example` in the repository root.

---

## CLI Usage

```
scribe [OPTIONS] IMAGE_DIR
```

`IMAGE_DIR` is the only required argument. It must be an existing directory.

### Options

| Flag | Short | Type | Default | Description |
|---|---|---|---|---|
| `--output` | `-o` | path | `notes.tex` (or config) | Destination `.tex` file. Created or overwritten unless `--append` is set. |
| `--course` | `-c` | string | (config or none) | Course name. Included in the metadata text sent to Claude and used to populate the document header. |
| `--teacher` | `-t` | string | (config or none) | Teacher/instructor name. Included in the metadata block. |
| `--date` | `-d` | string | none | Lecture date in any string format, conventionally `YYYY-MM-DD`. Included in the metadata block. |
| `--append` | `-a` | flag | off | Append output to an existing file instead of overwriting it. In append mode, a `% === New Transcription ===` comment separator is written before the new content. |
| `--watch` | `-w` | flag | off | Enable watch mode. See below. |
| `--watch-interval` | | integer | `10` | Seconds between directory scans in watch mode. |

### Examples

```bash
# Transcribe all images in ./lecture-photos, write to notes.tex
scribe ./lecture-photos --output notes.tex --course "Linear Algebra" --teacher "Dr. Chen" --date "2024-03-15"

# Short flags
scribe ./lecture-photos -o notes.tex -c "Topology" -t "Prof. Hoffman" -d "2024-04-01"

# Use config file defaults for course and teacher, override output
scribe ./lecture-photos -o week3.tex

# Append a second lecture session to an existing file
scribe ./lecture-photos-day2 -o notes.tex --append

# Watch a directory and transcribe new images as they appear
scribe ./lecture-photos -o notes.tex --watch --watch-interval 30
```

---

## Watch Mode

When `--watch` is active, Scribe enters an infinite polling loop:

1. Every `--watch-interval` seconds (default 10), the directory is scanned for supported image files.
2. Files that have already been processed in the current session are tracked by filename in memory.
3. Only newly discovered files are sent to Claude.
4. Output is always appended in watch mode regardless of the `--append` flag state.
5. Each batch of new images is processed as a single API call.
6. A dot (`.`) is printed to stdout when a poll cycle finds no new images.
7. Press `Ctrl+C` to stop. Scribe exits cleanly with code 0.

Errors during a single poll cycle (network errors, API errors, no valid images) are printed to stderr and the loop continues rather than exiting.

---

## Image Format Support and Preprocessing

Scribe accepts files with the following extensions (case-insensitive):

- `.jpg` / `.jpeg`
- `.png`
- `.heic` / `.heif` (requires `pillow-heif` to be installed)

Files are sorted lexicographically by filename before processing, which determines the order images appear in the transcription request. Naming files with zero-padded page numbers (e.g., `page-01.jpg`, `page-02.jpg`) ensures correct ordering.

For each file, Scribe:

1. Opens the file with Pillow (HEIC files are handled via the registered `pillow-heif` opener).
2. Verifies the file is a valid image using `Image.verify()`. Invalid files are skipped with a warning.
3. Converts the color mode to RGB. RGBA images are composited onto a white `(255, 255, 255)` background using the alpha channel as a mask. All other non-RGB modes are converted with `Image.convert("RGB")`.
4. Checks the PNG-encoded size. If it exceeds 20 MB, the image is resized proportionally using a square-root scaling formula with a 0.9 safety margin, then resampled with `Image.Resampling.LANCZOS`.
5. Saves the (possibly resized) image to an in-memory PNG buffer and base64-encodes the result.
6. All images are transmitted to the API as `image/png` regardless of their original format.

---

## LaTeX Output Format

The system prompt instructs Claude to produce a complete, standalone LaTeX document. The output is expected to conform to the following structure:

```latex
\documentclass{article}
% packages and preamble
\begin{document}
% transcribed content
\end{document}
```

Claude is instructed to:

- Preserve mathematical notation exactly as written.
- Use appropriate environments: `theorem`, `proof`, `equation`, `align`, etc.
- Maintain logical document structure with sections, subsections, and examples.
- Render diagrams as TikZ code where possible, or insert a comment placeholder.
- Annotate ambiguous handwriting with a LaTeX comment rather than guessing silently.

### Validation

Before saving, Scribe checks that the extracted code contains all three of these strings:

- `\documentclass`
- `\begin{document}`
- `\end{document}`

If any are missing, a warning is printed to stderr and a `ValueError` is raised, which causes a non-zero exit in single-run mode or a skipped cycle in watch mode.

### Append Separator

When writing in append mode, the following line is inserted before each new block:

```latex
% === New Transcription ===
```

---

## File Structure

```
Scribe-Lecture-to-LaTeX/
├── pyproject.toml              # Build config, dependencies, entry point
├── .scriberc.example           # Template config file for ~/.scriberc
├── .gitignore
└── src/
    └── scribe/
        ├── __init__.py         # Package version (0.1.0)
        ├── cli.py              # Click entry point, config loading, watch loop
        ├── transcribe.py       # API client, streaming, extraction, validation, save
        ├── image_utils.py      # File discovery, validation, resizing, base64 encoding
        └── exceptions.py       # ScribeError hierarchy
```

### Exception Hierarchy

```
ScribeError
├── ImageProcessingError
├── TranscriptionError
├── ValidationError
└── ConfigError
```

These custom exceptions are defined in `exceptions.py` but are not yet used as the primary error mechanism in the current codebase. Runtime errors currently propagate as `ValueError`, `IOError`, or Anthropic SDK exceptions (`APIError`, `RateLimitError`).

---

## Tech Stack

| Component | Library |
|---|---|
| CLI framework | Click 8 |
| Anthropic API client | anthropic (Python SDK) |
| Image processing | Pillow 10 |
| HEIC/HEIF support | pillow-heif |
| Build system | setuptools with pyproject.toml |
| Python | 3.8+ |

The Anthropic SDK's streaming interface (`client.messages.stream`) is used so that long transcriptions begin appearing before the full response is buffered. The model is hardcoded to `claude-3-5-sonnet-20241022` with `max_tokens=16000`.
