# Scribe Project Structure

## Directory Layout

```
scribe/
├── src/
│   └── scribe/
│       ├── __init__.py           # Package initialization
│       ├── cli.py                # Click CLI interface
│       ├── image_utils.py        # Image processing utilities
│       ├── transcribe.py         # Core transcription logic
│       └── exceptions.py         # Custom exceptions
├── venv/                         # Virtual environment
├── test_images/                  # Test image directory
├── pyproject.toml               # Project configuration
├── README.md                    # Main documentation
├── USAGE_EXAMPLES.md            # Usage examples
├── TESTING.md                   # Testing guide
├── PROJECT_STRUCTURE.md         # This file
├── .gitignore                   # Git ignore rules
└── .scriberc.example            # Example config file
```

## Module Overview

### src/scribe/__init__.py
- Package version and metadata

### src/scribe/cli.py
Main CLI interface using Click:
- Command-line argument parsing
- Config file loading from `~/.scriberc`
- Watch mode implementation
- Append mode support
- Error handling and user feedback

Key functions:
- `main()`: CLI entry point
- `load_config()`: Load settings from config file
- `get_api_key()`: Retrieve API key from environment

### src/scribe/image_utils.py
Image processing utilities:
- Load and validate images
- Sort by filename
- Resize large images (>20MB)
- Convert to base64
- HEIC support (optional with pillow-heif)

Key functions:
- `get_image_files()`: Find all images in directory
- `validate_image()`: Check if file is valid image
- `resize_image_if_needed()`: Resize large images
- `image_to_base64()`: Convert image to base64
- `load_images()`: Process all images in directory

### src/scribe/transcribe.py
Core transcription logic:
- Build API requests with images and metadata
- Stream responses from Claude
- Extract LaTeX code from response
- Validate output
- Handle rate limits with exponential backoff

Key functions:
- `build_user_message()`: Create API request content
- `extract_latex_code()`: Extract LaTeX from response
- `validate_latex_output()`: Validate LaTeX structure
- `transcribe_images()`: Main transcription function
- `save_latex()`: Write output to file

### src/scribe/exceptions.py
Custom exception classes:
- `ScribeError`: Base exception
- `ImageProcessingError`: Image processing errors
- `TranscriptionError`: Transcription errors
- `ValidationError`: Validation errors
- `ConfigError`: Configuration errors

## Configuration

### pyproject.toml
Project metadata and dependencies:
- Build system configuration
- Package dependencies
- Entry point for CLI command

### .scriberc (user config file)
Optional configuration file in home directory:
```
output = "notes.tex"
course = "Default Course"
teacher = "Default Teacher"
```

## Data Flow

1. **Input**: Directory of images (JPG/PNG/HEIC)
2. **Processing**:
   - Load and sort images by filename
   - Validate each image
   - Resize if needed (>20MB)
   - Convert to base64
3. **API Call**:
   - Build message with images + metadata
   - Stream response from Claude
   - Show progress indicators
4. **Output**:
   - Extract LaTeX code block
   - Validate structure
   - Write to file (with optional append)

## Key Features Implementation

### Watch Mode
- `cli.py`: Implements directory monitoring
- Tracks processed files in a set
- Polls directory at specified interval
- Auto-processes new images

### Append Mode
- `transcribe.py:save_latex()`: File mode 'a' vs 'w'
- Adds separator comment between sections

### Config File
- `cli.py:load_config()`: Parses simple key=value format
- Applies defaults before CLI args
- Located at `~/.scriberc`

### Error Handling
- Exponential backoff for rate limits
- Graceful degradation for invalid images
- Clear error messages to stderr
- Input validation at each step

### Streaming
- Uses Anthropic's streaming API
- Shows progress dots during transcription
- Immediate feedback to user

## Dependencies

### Core
- `anthropic>=0.40.0`: Claude API client
- `click>=8.0.0`: CLI framework
- `pillow>=10.0.0`: Image processing

### Optional
- `pillow-heif>=0.13.0`: HEIC/HEIF support

## Installation

### Development Install
```bash
python3 -m venv venv
source venv/bin/activate
pip install -e .
```

### User Install
```bash
pip install .
```

## Testing

See `TESTING.md` for comprehensive testing guide.

Quick test:
```bash
export ANTHROPIC_API_KEY="your-key"
scribe test_images --output test.tex
```

## Future Enhancements

Potential additions:
1. **OCR fallback**: Use local OCR for quick preview
2. **Batch processing**: Process multiple directories
3. **Output formats**: Markdown, HTML output options
4. **Interactive mode**: Review and edit before saving
5. **Diagram extraction**: Separate handling for diagrams
6. **Template support**: Custom LaTeX templates
7. **Parallel processing**: Process multiple images concurrently
8. **Cache support**: Cache processed images
9. **Git integration**: Auto-commit transcriptions
10. **Web interface**: Browser-based UI

## Architecture Decisions

### Why separate modules?
- **Modularity**: Easy to test and maintain
- **Reusability**: Functions can be imported by other tools
- **Clear separation**: CLI, processing, and API logic separate

### Why Click?
- **User-friendly**: Best CLI framework for Python
- **Documentation**: Auto-generated help text
- **Validation**: Built-in type checking and validation

### Why streaming?
- **Feedback**: Users see progress immediately
- **Efficiency**: Don't wait for entire response
- **UX**: Better perceived performance

### Why base64?
- **API requirement**: Anthropic API uses base64
- **Simplicity**: No need for file uploads
- **Reliability**: Works with all image formats

### Why PIL/Pillow?
- **Standard**: Industry standard for Python
- **Comprehensive**: Handles all common formats
- **Extensible**: Plugin system for additional formats
