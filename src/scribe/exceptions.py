"""Custom exceptions for Scribe."""


class ScribeError(Exception):
    """Base exception for Scribe."""
    pass


class ImageProcessingError(ScribeError):
    """Error during image processing."""
    pass


class TranscriptionError(ScribeError):
    """Error during transcription."""
    pass


class ValidationError(ScribeError):
    """Error during validation."""
    pass


class ConfigError(ScribeError):
    """Error in configuration."""
    pass
