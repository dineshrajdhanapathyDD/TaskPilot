"""Downloads folder organizer script.

Scans a Downloads folder, categorizes files by extension,
and moves them into category subfolders.
"""

from pathlib import Path
import shutil
import sys
import os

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


def scan_files(folder: Path) -> list[Path]:
    """Return top-level, non-hidden, regular files in folder.

    Args:
        folder: Directory to scan.
    Returns:
        List of Path objects for regular, non-hidden files at top level.
    """
    return [
        item
        for item in folder.iterdir()
        if item.is_file() and not item.name.startswith(".")
    ]


def categorize_file(filepath: Path) -> str:
    """Return category name for a file based on its extension.

    Args:
        filepath: Path to a file.
    Returns:
        Category name string (e.g., "Images", "Documents", "Other").
    """
    extension = filepath.suffix.lower()
    return EXTENSION_MAP.get(extension, "Other")


def resolve_destination(filepath: Path, category_folder: Path) -> Path:
    """Return final destination path, handling duplicates with (N) suffix.

    Args:
        filepath: Original file path.
        category_folder: Target category directory.
    Returns:
        Full destination Path. Uses filename (N).ext variant if duplicate exists.
    """
    stem = filepath.stem
    suffix = filepath.suffix
    dest = category_folder / filepath.name
    counter = 1
    while dest.exists():
        dest = category_folder / f"{stem} ({counter}){suffix}"
        counter += 1
    return dest


def move_file(filepath: Path, destination: Path) -> None:
    """Move a single file to destination, creating parent dirs as needed.

    Args:
        filepath: Source file path.
        destination: Full destination path including filename.
    Raises:
        PermissionError: If file cannot be moved due to permissions.
        OSError: If file is locked or in use.
    """
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(filepath), str(destination))


def organize(folder: Path) -> dict[str, list[str]]:
    """Orchestrate the full organize pipeline.

    Args:
        folder: Downloads directory to organize.
    Returns:
        Dict mapping category names to lists of moved filenames.
        Also contains "_errors" key with list of (filename, error_message) tuples.
    """
    results: dict[str, list[str]] = {"_errors": []}
    files = scan_files(folder)

    for filepath in files:
        category = categorize_file(filepath)
        category_folder = folder / category
        try:
            destination = resolve_destination(filepath, category_folder)
            move_file(filepath, destination)
            results.setdefault(category, []).append(filepath.name)
        except (PermissionError, OSError) as e:
            results["_errors"].append((filepath.name, str(e)))

    return results


def get_downloads_folder() -> Path:
    """Return the platform-appropriate default Downloads directory."""
    return Path.home() / "Downloads"


def main() -> None:
    """CLI entry point: parse args, run organize, print output."""
    if len(sys.argv) > 1:
        folder = Path(sys.argv[1])
    else:
        folder = get_downloads_folder()

    if not folder.is_dir():
        print(f"Error: '{folder}' is not a valid directory.", file=sys.stderr)
        sys.exit(1)

    results = organize(folder)

    # Print per-file move output
    for category, filenames in results.items():
        if category == "_errors":
            continue
        for filename in filenames:
            print(f"Moved: {filename} -> {category}/")

    # Print warnings for errors
    for filename, error_message in results.get("_errors", []):
        print(f"Warning: {filename} - {error_message}")

    # Calculate total files moved
    total = sum(
        len(filenames)
        for category, filenames in results.items()
        if category != "_errors"
    )

    if total == 0 and not results["_errors"]:
        print("No files found to organize.")
    else:
        print("\n--- Summary ---")
        for category, filenames in results.items():
            if category == "_errors":
                continue
            print(f"{category}: {len(filenames)} file(s)")
        print(f"Total: {total} file(s) moved")


if __name__ == "__main__":
    main()
