# Testing Scribe

## Prerequisites

1. Install the package:
```bash
python3 -m venv venv
source venv/bin/activate
pip install -e .
```

2. Set your Anthropic API key:
```bash
export ANTHROPIC_API_KEY="your-api-key-here"
```

## Running Tests

### Basic Test

1. Place some handwritten note images in a test directory:
```bash
mkdir test_images
# Add your JPG/PNG/HEIC images to test_images/
```

2. Run the transcription:
```bash
scribe test_images --output test_output.tex --course "Test Course"
```

3. Check the output:
```bash
cat test_output.tex
```

### Test Watch Mode

```bash
# Start watch mode
scribe test_images --output test_output.tex --watch

# In another terminal, add new images to test_images/
# The tool will automatically process them
```

### Test Append Mode

```bash
# First transcription
scribe test_images --output notes.tex

# Add more images
scribe test_images2 --output notes.tex --append
```

### Test Configuration File

```bash
# Create config file
cat > ~/.scriberc << EOF
output = "notes.tex"
course = "CS101"
teacher = "Dr. Smith"
EOF

# Now you can run with defaults
scribe test_images
```

## Manual Testing Checklist

- [ ] Basic transcription works
- [ ] Multiple image formats (JPG, PNG) work
- [ ] Large images are resized properly
- [ ] Output contains valid LaTeX
- [ ] Metadata (course, teacher, date) appears in output
- [ ] Watch mode detects new images
- [ ] Append mode works correctly
- [ ] Config file defaults are applied
- [ ] Error messages are clear and helpful
- [ ] Progress output is informative

## Known Issues

1. HEIC support requires `pillow-heif` to be properly installed
2. Very large batches of images may hit API rate limits
3. API key must be set in environment

## Example Output

The tool should produce a LaTeX document like:

```latex
\documentclass{article}
\usepackage{amsmath}
\usepackage{amssymb}

\title{Course Name - Lecture Notes}
\author{Teacher Name}
\date{Date}

\begin{document}

\maketitle

% Transcribed content here...

\end{document}
```
