"""Language-specific text analysis, deliberately outside the learning engine."""

from .text import MandarinPack, StructuralRTLReader, slice_utf16, utf16_length, utf16_span

__all__ = ["MandarinPack", "StructuralRTLReader", "slice_utf16", "utf16_length", "utf16_span"]
