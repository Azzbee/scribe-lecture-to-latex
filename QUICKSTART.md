# Scribe Quick Start Guide

## Installation (5 minutes)

```bash
cd scribe
python3 -m venv venv
source venv/bin/activate
pip install -e .
```

## Setup API Key

```bash
export ANTHROPIC_API_KEY="sk-ant-your-key-here"
```

Or add to your `~/.bashrc` or `~/.zshrc`:
```bash
echo 'export ANTHROPIC_API_KEY="sk-ant-your-key-here"' >> ~/.bashrc
source ~/.bashrc
```

## First Transcription

1. **Prepare images**:
   ```bash
   mkdir my-notes
   # Copy your handwritten note photos to my-notes/
   ```

2. **Run transcription**:
   ```bash
   scribe my-notes --output notes.tex --course "My Course"
   ```

3. **Check output**:
   ```bash
   cat notes.tex
   ```

4. **Compile (optional)**:
   ```bash
   pdflatex notes.tex
   open notes.pdf
   ```

## Common Commands

```bash
# Basic
scribe images/ -o output.tex

# With metadata
scribe images/ -o notes.tex -c "Physics" -t "Dr. Smith" -d "2024-03-15"

# Append to existing file
scribe new-images/ -o notes.tex --append

# Watch mode
scribe images/ -o notes.tex --watch
```

## Configuration File (Optional)

Create `~/.scriberc`:
```
output = notes.tex
course = CS101
teacher = Prof. Johnson
```

Then just run:
```bash
scribe images/
```

## Tips for Best Results

1. **Good lighting**: Clear, well-lit photos
2. **Numbered files**: Name files `01.jpg, 02.jpg, ...` for order
3. **Process together**: Send all lecture images at once for context
4. **Review output**: Always check the LaTeX for accuracy
5. **Iterative editing**: Use output as starting point, refine manually

## Troubleshooting

**Problem**: `ANTHROPIC_API_KEY not set`
- **Solution**: Export the environment variable

**Problem**: `No supported image files found`
- **Solution**: Check files are .jpg, .png, or .heic

**Problem**: Rate limit errors
- **Solution**: Process fewer images at once or wait a moment

## Getting Help

```bash
scribe --help
```

## Next Steps

- Read `USAGE_EXAMPLES.md` for advanced usage
- See `TESTING.md` for testing guide
- Check `PROJECT_STRUCTURE.md` for architecture details
