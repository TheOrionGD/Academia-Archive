"""
Unit tests for the FileLoader class.
"""

import os
import tempfile
import csv
import json
import pytest
from text_insight.utils.file_loader import FileLoader
from text_insight.exceptions import FileLoadError

def test_load_txt():
    # Create temp text file
    with tempfile.NamedTemporaryFile(suffix=".txt", delete=False, mode="w", encoding="utf-8") as f:
        f.write("Hello, World!\nThis is a test file.")
        temp_path = f.name
        
    try:
        content = FileLoader.load(temp_path)
        assert content == "Hello, World!\nThis is a test file."
    finally:
        os.remove(temp_path)

def test_load_csv_default_column():
    # Create temp CSV with default 'text' column
    with tempfile.NamedTemporaryFile(suffix=".csv", delete=False, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["id", "text", "extra"])
        writer.writerow([1, "Row 1 Content", "ignore"])
        writer.writerow([2, "Row 2 Content", "ignore"])
        temp_path = f.name
        
    try:
        content = FileLoader.load(temp_path)
        assert content == "Row 1 Content\nRow 2 Content"
    finally:
        os.remove(temp_path)

def test_load_csv_specific_column():
    # Create temp CSV and target a specific column
    with tempfile.NamedTemporaryFile(suffix=".csv", delete=False, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["id", "target_col", "extra"])
        writer.writerow([1, "Content A", "ignore"])
        writer.writerow([2, "Content B", "ignore"])
        temp_path = f.name
        
    try:
        content = FileLoader.load(temp_path, text_column="target_col")
        assert content == "Content A\nContent B"
    finally:
        os.remove(temp_path)

def test_load_json_default_keys():
    # Create temp JSON
    data = {
        "text": "Main body of JSON text",
        "extra": "ignore"
    }
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False, mode="w", encoding="utf-8") as f:
        json.dump(data, f)
        temp_path = f.name
        
    try:
        content = FileLoader.load(temp_path)
        assert content == "Main body of JSON text"
    finally:
        os.remove(temp_path)

def test_load_json_list():
    # Create temp JSON list
    data = [
        {"content": "Content Item 1"},
        {"content": "Content Item 2"}
    ]
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False, mode="w", encoding="utf-8") as f:
        json.dump(data, f)
        temp_path = f.name
        
    try:
        content = FileLoader.load(temp_path, text_column="content")
        assert content == "Content Item 1\nContent Item 2"
    finally:
        os.remove(temp_path)

def test_file_not_found():
    with pytest.raises(FileNotFoundError):
        FileLoader.load("non_existent_file.txt")

def test_invalid_extension_falls_back_to_txt():
    # FileLoader falls back to treating unknown extensions as .txt
    with tempfile.NamedTemporaryFile(suffix=".xyz", delete=False, mode="w", encoding="utf-8") as f:
        f.write("Unknown extension text.")
        temp_path = f.name
        
    try:
        content = FileLoader.load(temp_path)
        assert content == "Unknown extension text."
    finally:
        os.remove(temp_path)
