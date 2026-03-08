"""Core transcription logic using Claude's vision API."""

import re
import sys
import time
from typing import List, Tuple, Optional

from anthropic import Anthropic, APIError, RateLimitError


# System prompt for transcription
SYSTEM_PROMPT = """You are an expert at transcribing handwritten lecture notes to LaTeX.

Your task is to analyze the provided images of handwritten lecture notes and convert them into a well-formatted LaTeX document.

Guidelines:
1. Preserve the mathematical notation exactly as written
2. Maintain the logical structure (sections, subsections, theorems, proofs, examples)
3. Use appropriate LaTeX environments (theorem, proof, equation, align, etc.)
4. Include any diagrams as LaTeX tikz code if possible, or note where diagrams should be inserted
5. If handwriting is ambiguous, make your best interpretation and note it with a LaTeX comment
6. Output ONLY the LaTeX code in a single code block

The output should be a complete LaTeX document starting with:
```latex
\\documentclass{article}
...
\\begin{document}
...
\\end{document}
```
"""


def build_user_message(
    images: List[Tuple[str, str, str]],
    course: Optional[str] = None,
    teacher: Optional[str] = None,
    date: Optional[str] = None,
) -> List[dict]:
    """
    Build the user message content with images and metadata.

    Args:
        images: List of (filename, base64_data, media_type) tuples
        course: Course name
        teacher: Teacher name
        date: Lecture date

    Returns:
        List of content blocks for the API
    """
    content = []

    # Add metadata text
    metadata_parts = []
    if course:
        metadata_parts.append(f"Course: {course}")
    if teacher:
        metadata_parts.append(f"Teacher: {teacher}")
    if date:
        metadata_parts.append(f"Date: {date}")

    if metadata_parts:
        metadata_text = "Lecture notes metadata:\n" + "\n".join(metadata_parts) + "\n\n"
        content.append({"type": "text", "text": metadata_text})

    # Add instruction text
    content.append({
        "type": "text",
        "text": f"Please transcribe the following {len(images)} images of handwritten lecture notes to LaTeX:"
    })

    # Add all images
    for filename, base64_data, media_type in images:
        content.append({
            "type": "image",
            "source": {
                "type": "base64",
                "media_type": media_type,
                "data": base64_data,
            }
        })

    return content


def extract_latex_code(response_text: str) -> str:
    """
    Extract LaTeX code from Claude's response.

    Args:
        response_text: Full response text from Claude

    Returns:
        Extracted LaTeX code

    Raises:
        ValueError: If no LaTeX code block found
    """
    # Look for code block with latex/tex marker
    patterns = [
        r"```latex\n(.*?)```",
        r"```tex\n(.*?)```",
        r"```\n(.*?)```",
    ]

    for pattern in patterns:
        match = re.search(pattern, response_text, re.DOTALL)
        if match:
            latex_code = match.group(1).strip()
            # Validate it looks like LaTeX
            if "\\begin{document}" in latex_code:
                return latex_code

    raise ValueError("No valid LaTeX code block found in response")


def validate_latex_output(latex_code: str) -> bool:
    """
    Validate that LaTeX output is well-formed.

    Args:
        latex_code: LaTeX code to validate

    Returns:
        True if valid, False otherwise
    """
    required_elements = [
        "\\documentclass",
        "\\begin{document}",
        "\\end{document}",
    ]

    for element in required_elements:
        if element not in latex_code:
            print(f"Warning: Missing required element: {element}", file=sys.stderr)
            return False

    return True


def transcribe_images(
    images: List[Tuple[str, str, str]],
    api_key: str,
    course: Optional[str] = None,
    teacher: Optional[str] = None,
    date: Optional[str] = None,
    max_retries: int = 3,
) -> str:
    """
    Transcribe images to LaTeX using Claude's vision API.

    Args:
        images: List of (filename, base64_data, media_type) tuples
        api_key: Anthropic API key
        course: Course name
        teacher: Teacher name
        date: Lecture date
        max_retries: Maximum number of retries for rate limits

    Returns:
        LaTeX code as string

    Raises:
        ValueError: If transcription fails or output is invalid
        APIError: If API request fails after retries
    """
    client = Anthropic(api_key=api_key)

    # Build the message
    user_content = build_user_message(images, course, teacher, date)

    print(f"Sending {len(images)} images to Claude for transcription...", file=sys.stderr)

    # Try with exponential backoff
    for attempt in range(max_retries):
        try:
            response_text = ""

            # Stream the response
            with client.messages.stream(
                model="claude-3-5-sonnet-20241022",
                max_tokens=16000,
                system=SYSTEM_PROMPT,
                messages=[{
                    "role": "user",
                    "content": user_content
                }]
            ) as stream:
                print("Receiving response from Claude:", file=sys.stderr)
                for text in stream.text_stream:
                    response_text += text
                    # Show progress
                    if len(response_text) % 100 == 0:
                        print(".", end="", file=sys.stderr, flush=True)

            print("\nTranscription complete!", file=sys.stderr)

            # Extract LaTeX code
            latex_code = extract_latex_code(response_text)

            # Validate output
            if not validate_latex_output(latex_code):
                raise ValueError("Generated LaTeX output is incomplete or invalid")

            return latex_code

        except RateLimitError as e:
            if attempt < max_retries - 1:
                wait_time = (2 ** attempt) * 2  # Exponential backoff: 2, 4, 8 seconds
                print(f"\nRate limit hit. Waiting {wait_time} seconds before retry...", file=sys.stderr)
                time.sleep(wait_time)
            else:
                raise APIError(f"Rate limit exceeded after {max_retries} attempts") from e

        except APIError as e:
            if attempt < max_retries - 1:
                wait_time = (2 ** attempt) * 2
                print(f"\nAPI error: {e}. Retrying in {wait_time} seconds...", file=sys.stderr)
                time.sleep(wait_time)
            else:
                raise

    raise APIError(f"Transcription failed after {max_retries} attempts")


def save_latex(latex_code: str, output_path: str, append: bool = False) -> None:
    """
    Save LaTeX code to file.

    Args:
        latex_code: LaTeX code to save
        output_path: Path to output file
        append: If True, append to existing file

    Raises:
        IOError: If file cannot be written
    """
    mode = "a" if append else "w"

    try:
        with open(output_path, mode, encoding="utf-8") as f:
            if append:
                f.write("\n\n% === New Transcription ===\n\n")
            f.write(latex_code)

        print(f"\nLaTeX saved to: {output_path}", file=sys.stderr)

    except IOError as e:
        raise IOError(f"Failed to write output file: {e}")
