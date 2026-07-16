# Design Document

## Overview

The Downloads Organizer is a single-file Python script (`organize_downloads.py`) that scans a Downloads folder, categorizes files by extension, and moves them into category subfolders. The design prioritizes simplicity — no external dependencies, pure standard library usage, and a clear functional pipeline: scan → categorize → move → report.

## Architecture

The script follows a linear pipeline architecture:

```
CLI Entry → Scan Files → Categorize → Move Files → Print Summary
```

There is no need for classes or complex abstractions. The script is composed of pure functions for testability, with a thin `main()` entry point that handles CLI parsing and orchestrates the pipeline.

## Components

### Module: `organize_downloads.py`

Single-file script with the following functions:

```python
# Extension-to-category mapping
EXTENSION_MAP: dict[str, str]

def get_downloads_folder() -> Path:
    """Return the platform-appropriate default Downloads directory."""

def scan_files(folder: Path) -> list[Path]:
    """Return top-level, non-hidden, regular files in folder."""

def categorize_file(filepath: Path) -> str:
    """Return category name for a file based on its extension."""

def resolve_destination(filepath: Path, category_folder: Path) -> Path:
    """Return final destination path, handling duplicates with (N) suffix."""

def move_file(filepath: Path, destination: Path) -> None:
    """Move a single file to destination, creating parent dirs as needed."""

def organize(folder: Path) -> dict[str, list[str]]:
    """Orchestrate the full organize pipeline. Returns results dict."""

def main() -> None:
    """CLI entry point: parse args, run organize, print output."""
```

## Interfaces

### CLI Interface

```
python organize_downloads.py [path]
```

- `path` (optional): Path to the downloads folder to organize. Defaults to the system Downloads directory.
- Exit code 0: Success (including when no files found).
- Exit code 1: Specified folder does not exist.

### Function Interfaces

```python
def scan_files(folder: Path) -> list[Path]:
    """
    Args:
        folder: Directory to scan.
    Returns:
        List of Path objects for regular, non-hidden files at top level.
    """

def categorize_file(filepath: Path) -> str:
    """
    Args:
        filepath: Path to a file.
    Returns:
        Category name string (e.g., "Images", "Documents", "Other").
    """

def resolve_destination(filepath: Path, category_folder: Path) -> Path:
    """
    Args:
        filepath: Original file path.
        category_folder: Target category directory.
    Returns:
        Full destination Path. If filename (N).ext variant if duplicate exists.
    """

def move_file(filepath: Path, destination: Path) -> None:
    """
    Args:
        filepath: Source file path.
        destination: Full destination path including filename.
    Raises:
        PermissionError: If file cannot be moved due to permissions.
        OSError: If file is locked or in use.
    """

def organize(folder: Path) -> dict[str, list[str]]:
    """
    Args:
        folder: Downloads directory to organize.
    Returns:
        Dict mapping category names to lists of moved filenames.
        Also contains "_errors" key with list of (filename, error_message) tuples.
    """
```

## Data Model

### Extension Map

A flat dictionary mapping lowercase extensions (with dot) to category names:

```python
EXTENSION_MAP: dict[str, str] = {
    ".pdf": "Documents",
    ".doc": "Documents",
    ".docx": "Documents",
    ".txt": "Documents",
    ".odt": "Documents",
    ".rtf": "Documents",
    ".xls": "Documents",
    ".xlsx": "Documents",
    ".ppt": "Documents",
    ".pptx": "Documents",
    ".csv": "Documents",
    ".jpg": "Images",
    ".jpeg": "Images",
    ".png": "Images",
    ".gif": "Images",
    ".bmp": "Images",
    ".svg": "Images",
    ".webp": "Images",
    ".tiff": "Images",
    ".mp4": "Videos",
    ".avi": "Videos",
    ".mkv": "Videos",
    ".mov": "Videos",
    ".wmv": "Videos",
    ".flv": "Videos",
    ".mp3": "Audio",
    ".wav": "Audio",
    ".flac": "Audio",
    ".aac": "Audio",
    ".ogg": "Audio",
    ".wma": "Audio",
    ".zip": "Archives",
    ".rar": "Archives",
    ".7z": "Archives",
    ".tar": "Archives",
    ".gz": "Archives",
    ".bz2": "Archives",
    ".py": "Code",
    ".js": "Code",
    ".ts": "Code",
    ".html": "Code",
    ".css": "Code",
    ".java": "Code",
    ".c": "Code",
    ".cpp": "Code",
    ".go": "Code",
    ".rs": "Code",
    ".exe": "Executables",
    ".msi": "Executables",
    ".dmg": "Executables",
    ".app": "Executables",
    ".deb": "Executables",
    ".rpm": "Executables",
}
```

### Organize Result

```python
{
    "Images": ["photo.png", "screenshot.jpg"],
    "Documents": ["report.pdf"],
    "_errors": [("locked.doc", "File is in use")],
}
```

## Error Handling

| Scenario | Behavior |
|----------|----------|
| Folder does not exist | Print error to stderr, exit code 1 |
| Permission error on file | Log warning, skip file, continue |
| File locked/in use | Log warning, skip file, continue |
| Category folder creation fails | Log warning, skip file, continue |

Errors are collected in the `_errors` key of the result dict and printed as warnings in the summary output. The script never aborts mid-execution due to a single file failure.

## Duplicate Resolution Algorithm

```python
def resolve_destination(filepath: Path, category_folder: Path) -> Path:
    stem = filepath.stem
    suffix = filepath.suffix
    dest = category_folder / filepath.name
    counter = 1
    while dest.exists():
        dest = category_folder / f"{stem} ({counter}){suffix}"
        counter += 1
    return dest
```

The algorithm finds the lowest positive integer N such that `filename (N).ext` does not exist in the destination folder.

## Output Format

Per-file output:
```
Moved: report.pdf -> Documents/
Moved: photo.png -> Images/
Warning: locked.doc - Permission denied
```

Summary output:
```
--- Summary ---
Documents: 1 file(s)
Images: 1 file(s)
Total: 2 file(s) moved
```

Empty folder output:
```
No files found to organize.
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system — essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Scanner completeness and filtering

*For any* directory containing a mix of regular files, subdirectories, and hidden files, the `scan_files` function SHALL return exactly the set of non-hidden regular files at the top level — no directories, no hidden files, no files from subdirectories.

**Validates: Requirements 1.1, 1.2, 1.3**

### Property 2: Categorization correctness

*For any* file with an extension present in the Extension_Map, `categorize_file` SHALL return the corresponding category name; and *for any* file with an extension not in the Extension_Map, `categorize_file` SHALL return "Other".

**Validates: Requirements 2.2, 2.3**

### Property 3: Case-insensitive extension matching

*For any* file extension and *for any* case variation of that extension (e.g., `.PDF`, `.Pdf`, `.pdf`), `categorize_file` SHALL return the same category.

**Validates: Requirements 2.4**

### Property 4: File movement correctness

*For any* set of files in a Downloads folder, after running the organizer, each successfully moved file SHALL exist in the correct category subfolder with its original filename preserved (or a valid duplicate-suffixed name).

**Validates: Requirements 3.1, 3.3**

### Property 5: Duplicate naming uniqueness and format

*For any* filename that already exists N times in the destination folder, `resolve_destination` SHALL produce a path with the format `filename (N).ext` where N is the lowest positive integer producing a unique name, and the original extension is preserved.

**Validates: Requirements 4.1, 4.2**

### Property 6: Summary count accuracy

*For any* execution of the organizer, the summary output SHALL report file counts per category that exactly match the number of files actually moved to each category folder.

**Validates: Requirements 5.1**

### Property 7: Per-file output completeness

*For any* file that is successfully moved by the organizer, the output SHALL contain a line identifying that file's original name and its destination category.

**Validates: Requirements 5.2**

### Property 8: Error resilience

*For any* set of files where one or more files fail to move (due to permission errors or file locks), all remaining files SHALL still be processed and moved to their correct destinations.

**Validates: Requirements 6.1, 6.3**
