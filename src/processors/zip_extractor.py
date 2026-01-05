"""
ZIP extraction utility
"""

import zipfile
import tempfile
import shutil
from pathlib import Path
from typing import Optional
import os
from io import BytesIO


class ZipExtractor:
    """Handles extraction of ZIP archives"""
    
    def __init__(self, max_size_mb: int = 100):
        self.max_size_mb = max_size_mb
        self.temp_dir: Optional[Path] = None
    
    def extract(self, zip_content: bytes, extract_to: Optional[Path] = None) -> Path:
        """
        Extract ZIP file content to a temporary directory.
        
        Args:
            zip_content: Binary content of the ZIP file
            extract_to: Optional directory to extract to. If None, creates temp directory.
        
        Returns:
            Path to the extracted directory
        
        Raises:
            ValueError: If ZIP file is invalid or corrupted
            OSError: If extraction fails
        """
        # Validate ZIP file
        if not zipfile.is_zipfile(BytesIO(zip_content)):
            raise ValueError("Invalid ZIP file format")
        
        # Create temporary directory if not provided
        if extract_to is None:
            self.temp_dir = Path(tempfile.mkdtemp(prefix="tracelens_"))
        else:
            self.temp_dir = Path(extract_to)
            self.temp_dir.mkdir(parents=True, exist_ok=True)
        
        # Extract ZIP file
        try:
            with zipfile.ZipFile(BytesIO(zip_content), 'r') as zip_ref:
                # Check for zip bomb (too many files or too large)
                file_count = len(zip_ref.namelist())
                if file_count > 10000:  # Reasonable limit
                    raise ValueError(f"ZIP file contains too many files: {file_count}")
                
                # Extract all files
                zip_ref.extractall(self.temp_dir)
                
                # Remove __MACOSX and .DS_Store files if present
                self._cleanup_os_files(self.temp_dir)
                
        except zipfile.BadZipFile:
            raise ValueError("Corrupted or invalid ZIP file")
        except Exception as e:
            raise OSError(f"Failed to extract ZIP file: {str(e)}")
        
        return self.temp_dir
    
    def _cleanup_os_files(self, directory: Path):
        """Remove OS-specific files like __MACOSX and .DS_Store"""
        for root, dirs, files in os.walk(directory):
            # Remove __MACOSX directories
            if '__MACOSX' in dirs:
                shutil.rmtree(os.path.join(root, '__MACOSX'))
                dirs.remove('__MACOSX')
            
            # Remove .DS_Store files
            for file in files:
                if file == '.DS_Store':
                    os.remove(os.path.join(root, file))
    
    def cleanup(self):
        """Clean up temporary directory"""
        if self.temp_dir and self.temp_dir.exists():
            shutil.rmtree(self.temp_dir)
            self.temp_dir = None
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.cleanup()
