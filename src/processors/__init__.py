"""
File Processing Module
Handles ZIP extraction, code parsing, and structure representation
"""

from .processor import CodeProcessor
from .models import (
    CodeStructure,
    CodeFile,
    Function,
    Class,
    CodeLocation,
    Language
)
from .zip_extractor import ZipExtractor
from .language_detector import LanguageDetector

__all__ = [
    'CodeProcessor',
    'CodeStructure',
    'CodeFile',
    'Function',
    'Class',
    'CodeLocation',
    'Language',
    'ZipExtractor',
    'LanguageDetector',
]
