"""Command-line interface for Scribe."""

import os
import sys
import time
from pathlib import Path
from typing import Optional

import click

from .image_utils import load_images
from .transcribe import transcribe_images, save_latex


def load_config() -> dict:
    """
    Load configuration from .scriberc file in home directory.

    Returns:
        Dictionary of configuration values
    """
    config = {}
    config_path = Path.home() / ".scriberc"

    if config_path.exists():
        try:
            with open(config_path, "r") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#") and "=" in line:
                        key, value = line.split("=", 1)
                        config[key.strip()] = value.strip().strip('"').strip("'")
        except Exception as e:
            click.echo(f"Warning: Failed to load config from {config_path}: {e}", err=True)

    return config


def get_api_key() -> str:
    """
    Get Anthropic API key from environment.

    Returns:
        API key string

    Raises:
        click.ClickException: If API key not found
    """
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise click.ClickException(
            "ANTHROPIC_API_KEY environment variable not set.\n"
            "Get your API key at: https://console.anthropic.com/"
        )
    return api_key


@click.command()
@click.argument("image_dir", type=click.Path(exists=True, path_type=Path))
@click.option(
    "--output", "-o",
    type=click.Path(path_type=Path),
    help="Output LaTeX file path"
)
@click.option(
    "--course", "-c",
    type=str,
    help="Course name"
)
@click.option(
    "--teacher", "-t",
    type=str,
    help="Teacher name"
)
@click.option(
    "--date", "-d",
    type=str,
    help="Lecture date (YYYY-MM-DD)"
)
@click.option(
    "--append", "-a",
    is_flag=True,
    help="Append to existing output file"
)
@click.option(
    "--watch", "-w",
    is_flag=True,
    help="Watch directory for new images and auto-transcribe"
)
@click.option(
    "--watch-interval",
    type=int,
    default=10,
    help="Watch mode: seconds between checks (default: 10)"
)
def main(
    image_dir: Path,
    output: Optional[Path],
    course: Optional[str],
    teacher: Optional[str],
    date: Optional[str],
    append: bool,
    watch: bool,
    watch_interval: int,
):
    """
    Scribe: Convert handwritten lecture notes to LaTeX using Claude's vision API.

    IMAGE_DIR: Directory containing image files (JPG, PNG, HEIC)

    Examples:

    \b
    # Basic usage
    scribe /path/to/images --output notes.tex --course "CS101"

    \b
    # With metadata
    scribe ./images -o notes.tex -c "Physics" -t "Dr. Smith" -d "2024-03-15"

    \b
    # Append to existing file
    scribe ./images -o notes.tex --append

    \b
    # Watch mode (auto-transcribe new images)
    scribe ./images -o notes.tex --watch
    """
    # Load config file defaults
    config = load_config()

    # Apply defaults from config if not provided
    if not output:
        output = Path(config.get("output", "notes.tex"))
    if not course:
        course = config.get("course")
    if not teacher:
        teacher = config.get("teacher")

    # Get API key
    try:
        api_key = get_api_key()
    except click.ClickException as e:
        click.echo(str(e), err=True)
        sys.exit(1)

    # Show configuration
    click.echo(f"Image directory: {image_dir}")
    click.echo(f"Output file: {output}")
    if course:
        click.echo(f"Course: {course}")
    if teacher:
        click.echo(f"Teacher: {teacher}")
    if date:
        click.echo(f"Date: {date}")
    click.echo()

    if watch:
        # Watch mode
        click.echo(f"Watch mode enabled. Checking every {watch_interval} seconds.")
        click.echo("Press Ctrl+C to stop.\n")

        processed_files = set()

        try:
            while True:
                try:
                    # Get current images
                    images = load_images(image_dir)
                    image_names = {name for name, _, _ in images}

                    # Find new images
                    new_images = [(name, data, media) for name, data, media in images
                                  if name not in processed_files]

                    if new_images:
                        click.echo(f"\nFound {len(new_images)} new images")

                        # Transcribe new images
                        latex_code = transcribe_images(
                            new_images,
                            api_key,
                            course=course,
                            teacher=teacher,
                            date=date
                        )

                        # Save output (always append in watch mode)
                        save_latex(latex_code, str(output), append=True)

                        # Mark as processed
                        processed_files.update(name for name, _, _ in new_images)

                        click.echo(f"Processed {len(new_images)} images. Total: {len(processed_files)}")

                    else:
                        click.echo(".", nl=False)

                except ValueError as e:
                    click.echo(f"\nError: {e}", err=True)

                except Exception as e:
                    click.echo(f"\nError during transcription: {e}", err=True)

                time.sleep(watch_interval)

        except KeyboardInterrupt:
            click.echo("\n\nWatch mode stopped.")
            sys.exit(0)

    else:
        # Single run mode
        try:
            # Load images
            images = load_images(image_dir)

            # Transcribe
            latex_code = transcribe_images(
                images,
                api_key,
                course=course,
                teacher=teacher,
                date=date
            )

            # Save output
            save_latex(latex_code, str(output), append=append)

            click.echo("\nTranscription complete!")

        except ValueError as e:
            click.echo(f"Error: {e}", err=True)
            sys.exit(1)

        except Exception as e:
            click.echo(f"Error during transcription: {e}", err=True)
            sys.exit(1)


if __name__ == "__main__":
    main()
