"""
File loader utility for the Texnlporx NLP system.
Supports TXT, CSV, JSON, and PDF formats.
"""

import os
import csv
import json
from typing import Optional, Union, List
from text_insight.exceptions import FileLoadError

class FileLoader:
    """Loads and extracts text content from various file formats."""
    
    @staticmethod
    def load(file_path: str, encoding: str = "utf-8", text_column: Optional[str] = None) -> str:
        """
        Load and extract text from a file based on its extension.
        
        Args:
            file_path: Path to the target file.
            encoding: Encoding to use when opening text-based files.
            text_column: Column name to extract from CSV or key for JSON (optional).
            
        Returns:
            Extracted text content as a string.
            
        Raises:
            FileLoadError: If file reading or parsing fails.
            FileNotFoundError: If the file does not exist.
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
            
        ext = os.path.splitext(file_path)[1].lower()
        
        try:
            if ext == '.txt':
                return FileLoader._load_txt(file_path, encoding)
            elif ext == '.csv':
                return FileLoader._load_csv(file_path, encoding, text_column)
            elif ext == '.json':
                return FileLoader._load_json(file_path, encoding, text_column)
            elif ext == '.pdf':
                return FileLoader._load_pdf(file_path)
            else:
                # Default fallback: try reading as plain text
                return FileLoader._load_txt(file_path, encoding)
        except Exception as e:
            raise FileLoadError(f"Failed to load file '{file_path}': {str(e)}") from e
            
    @staticmethod
    def _load_txt(file_path: str, encoding: str) -> str:
        """Load a plain text file."""
        try:
            with open(file_path, 'r', encoding=encoding) as f:
                return f.read()
        except UnicodeDecodeError:
            # Fallback to Latin-1 encoding
            with open(file_path, 'r', encoding='latin-1') as f:
                return f.read()
                
    @staticmethod
    def _load_csv(file_path: str, encoding: str, text_column: Optional[str]) -> str:
        """Load text content from a CSV file."""
        texts: List[str] = []
        try:
            # Try to detect CSV structure with a fallback open
            with open(file_path, 'r', encoding=encoding, newline='') as f:
                reader = csv.reader(f)
                header = next(reader, None)
                
                if not header:
                    return ""
                    
                target_col_idx = -1
                if text_column:
                    # Match case-insensitively or exactly
                    for idx, col in enumerate(header):
                        if col.strip().lower() == text_column.strip().lower():
                            target_col_idx = idx
                            break
                else:
                    # Look for common text fields
                    common_fields = {'text', 'content', 'body', 'message', 'sentence', 'review', 'comment'}
                    for idx, col in enumerate(header):
                        if col.strip().lower() in common_fields:
                            target_col_idx = idx
                            break
                            
                # Default to column 0 if no specific text column is found
                if target_col_idx == -1:
                    target_col_idx = 0
                    
                # Extract rows
                f.seek(0)
                # Re-skip header
                dict_reader = csv.reader(f)
                next(dict_reader, None)
                for row in dict_reader:
                    if row and len(row) > target_col_idx:
                        val = row[target_col_idx].strip()
                        if val:
                            texts.append(val)
                            
            return "\n".join(texts)
        except Exception as e:
            raise ValueError(f"CSV parsing error: {str(e)}") from e

    @staticmethod
    def _load_json(file_path: str, encoding: str, text_key: Optional[str]) -> str:
        """Load text content from a JSON file."""
        try:
            with open(file_path, 'r', encoding=encoding) as f:
                data = json.load(f)
                
            return FileLoader._extract_json_text(data, text_key)
        except Exception as e:
            raise ValueError(f"JSON parsing error: {str(e)}") from e
            
    @staticmethod
    def _extract_json_text(data: Union[dict, list, str], text_key: Optional[str]) -> str:
        """Helper to recursively scan JSON content and extract text fields."""
        if isinstance(data, str):
            return data
            
        if isinstance(data, list):
            # Join elements
            extracted = [FileLoader._extract_json_text(item, text_key) for item in data]
            return "\n".join([e for e in extracted if e])
            
        if isinstance(data, dict):
            # If text_key specified, try to fetch it
            if text_key and text_key in data:
                return FileLoader._extract_json_text(data[text_key], text_key)
                
            # If no key specified, search for typical fields
            common_keys = {'text', 'content', 'body', 'message', 'description', 'data'}
            for key in common_keys:
                if key in data:
                    return FileLoader._extract_json_text(data[key], text_key)
                    
            # Fallback: concatenate all string values in the dict
            vals = []
            for k, v in data.items():
                if isinstance(v, str):
                    vals.append(v)
                elif isinstance(v, (dict, list)):
                    res = FileLoader._extract_json_text(v, text_key)
                    if res:
                        vals.append(res)
            return "\n".join(vals)
            
        return ""

    @staticmethod
    def _load_pdf(file_path: str) -> str:
        """Extract text from a PDF file using pypdf or PyPDF2 fallbacks."""
        pages_text: List[str] = []
        
        # 1. Try pypdf (modern)
        try:
            import pypdf
            reader = pypdf.PdfReader(file_path)
            for page in reader.pages:
                t = page.extract_text()
                if t:
                    pages_text.append(t)
            return "\n".join(pages_text)
        except Exception:
            pass
            
        # 2. Try PyPDF2 (legacy fallback)
        try:
            import PyPDF2
            reader = PyPDF2.PdfReader(file_path)
            for page in reader.pages:
                t = page.extract_text()
                if t:
                    pages_text.append(t)
            return "\n".join(pages_text)
        except Exception as e:
            raise ValueError(f"PDF extraction failed using all available drivers: {str(e)}") from e
