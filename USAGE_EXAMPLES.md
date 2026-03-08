# Scribe Usage Examples

## Basic Usage

### Simple Transcription

Transcribe a folder of handwritten notes:

```bash
scribe ~/Desktop/lecture-photos --output lecture1.tex --course "Calculus II"
```

### With Full Metadata

Include all metadata for better context:

```bash
scribe ./images \
  --output lecture.tex \
  --course "Linear Algebra" \
  --teacher "Dr. Johnson" \
  --date "2024-03-15"
```

### Short Options

Use abbreviated flags:

```bash
scribe ./images -o notes.tex -c "Physics 101" -t "Prof. Smith" -d "2024-03-15"
```

## Advanced Features

### Append Mode

Add new notes to an existing LaTeX file:

```bash
# First lecture
scribe lecture1-images --output course-notes.tex --course "CS101"

# Second lecture - append to same file
scribe lecture2-images --output course-notes.tex --append
```

### Watch Mode

Automatically process new images as they're added:

```bash
# Start watching a folder
scribe ~/Documents/lectures --output notes.tex --watch

# The tool will process new images every 10 seconds (default)
# Press Ctrl+C to stop
```

### Custom Watch Interval

Check for new images more or less frequently:

```bash
# Check every 30 seconds
scribe ./images --output notes.tex --watch --watch-interval 30

# Check every 5 seconds
scribe ./images --output notes.tex --watch --watch-interval 5
```

## Configuration File

### Creating a Config File

Create `~/.scriberc` with default values:

```bash
cat > ~/.scriberc << 'EOF'
output = "notes.tex"
course = "My Default Course"
teacher = "Dr. Default"
EOF
```

### Using Defaults

Once configured, you can omit common options:

```bash
# Uses defaults from ~/.scriberc
scribe ./images

# Override specific defaults
scribe ./images --course "Different Course"
```

## Workflows

### Daily Lecture Workflow

```bash
# 1. Take photos of handwritten notes with phone
# 2. Transfer to computer folder: ~/Desktop/lecture-2024-03-15
# 3. Transcribe
scribe ~/Desktop/lecture-2024-03-15 \
  -o ~/Documents/courses/cs101/lecture-notes.tex \
  -c "CS101" \
  -d "2024-03-15" \
  --append
# 4. Compile LaTeX to check output
# 5. Edit as needed
```

### Multi-Session Course Notes

```bash
# Keep all course notes in one file
export COURSE_DIR=~/Documents/linear-algebra

# Lecture 1
scribe ~/Photos/lecture1 -o "$COURSE_DIR/notes.tex" -c "Linear Algebra"

# Lecture 2
scribe ~/Photos/lecture2 -o "$COURSE_DIR/notes.tex" --append

# Lecture 3
scribe ~/Photos/lecture3 -o "$COURSE_DIR/notes.tex" --append

# Compile final document
cd "$COURSE_DIR"
pdflatex notes.tex
```

### Real-Time Transcription

For live note-taking during lecture:

```bash
# Terminal 1: Start watch mode
scribe ~/sync/lecture-notes --output live-notes.tex --watch --watch-interval 5

# During lecture:
# - Take photo on phone
# - Save to ~/sync/lecture-notes (via Dropbox, iCloud, etc.)
# - Tool automatically processes it within 5 seconds
```

## Tips

1. **Image Quality**: For best results, use good lighting and take clear photos
2. **Image Order**: Name files with numbers (01.jpg, 02.jpg) to preserve order
3. **Batch Processing**: Process all images at once for better context
4. **Review Output**: Always review the LaTeX output for accuracy
5. **Edit Iteratively**: Start with auto-transcription, then refine manually

## Troubleshooting

### API Key Not Set

```bash
export ANTHROPIC_API_KEY="sk-ant-..."
# Or add to ~/.bashrc or ~/.zshrc
```

### No Images Found

```bash
# Check directory contains supported formats
ls -la your-image-dir/
# Supported: .jpg, .jpeg, .png, .heic
```

### Large Images

Images over 20MB are automatically resized. For manual control:

```bash
# Use ImageMagick to resize before processing
mogrify -resize 50% *.jpg
```

### Rate Limits

If you hit rate limits:
- Process fewer images at once
- Wait and retry (tool has automatic retry with backoff)
- Check your API plan limits
