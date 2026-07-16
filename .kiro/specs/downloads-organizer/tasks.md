# Implementation Plan: Downloads Organizer

## Overview

Implement a single-file Python script (`organize_downloads.py`) that scans a Downloads folder, categorizes files by extension using a predefined mapping, moves them into category subfolders, handles duplicates and errors gracefully, and prints a summary report. The implementation follows a linear pipeline: scan → categorize → move → report.

## Tasks

- [ ] 1. Create script skeleton and extension map
  - [ ] 1.1 Create `organize_downloads.py` with EXTENSION_MAP and imports
    - Create the file with all standard library imports (`pathlib`, `shutil`, `sys`, `os`)
    - Define the full `EXTENSION_MAP` dictionary mapping extensions to category names
    - Include all categories: Documents, Images, Videos, Audio, Archives, Code, Executables
    - _Requirements: 2.1_

  - [ ] 1.2 Implement `get_downloads_folder()` function
    - Return platform-appropriate default Downloads directory using `Path.home() / "Downloads"`
    - _Requirements: 5.4_

- [ ] 2. Implement file scanning
  - [ ] 2.1 Implement `scan_files(folder)` function
    - Iterate top-level items in the given folder using `Path.iterdir()`
    - Filter to regular files only (exclude directories via `is_file()`)
    - Exclude hidden files (names starting with `.`)
    - Return list of qualifying Path objects
    - _Requirements: 1.1, 1.2, 1.3_

  - [ ]* 2.2 Write property test for `scan_files`
    - **Property 1: Scanner completeness and filtering**
    - **Validates: Requirements 1.1, 1.2, 1.3**

- [ ] 3. Implement categorization logic
  - [ ] 3.1 Implement `categorize_file(filepath)` function
    - Extract file extension using `Path.suffix`
    - Convert extension to lowercase for case-insensitive matching
    - Look up extension in EXTENSION_MAP
    - Return corresponding category name, or "Other" if not found
    - _Requirements: 2.2, 2.3, 2.4_

  - [ ]* 3.2 Write property test for `categorize_file` correctness
    - **Property 2: Categorization correctness**
    - **Validates: Requirements 2.2, 2.3**

  - [ ]* 3.3 Write property test for case-insensitive matching
    - **Property 3: Case-insensitive extension matching**
    - **Validates: Requirements 2.4**

- [ ] 4. Implement duplicate resolution and file movement
  - [ ] 4.1 Implement `resolve_destination(filepath, category_folder)` function
    - Compute initial destination as `category_folder / filepath.name`
    - If destination exists, increment counter and try `stem (N).suffix` pattern
    - Return first non-existing path
    - _Requirements: 4.1, 4.2_

  - [ ]* 4.2 Write property test for `resolve_destination`
    - **Property 5: Duplicate naming uniqueness and format**
    - **Validates: Requirements 4.1, 4.2**

  - [ ] 4.3 Implement `move_file(filepath, destination)` function
    - Create parent directories with `mkdir(parents=True, exist_ok=True)`
    - Move file using `shutil.move()`
    - Let PermissionError and OSError propagate for caller to handle
    - _Requirements: 3.1, 3.2, 3.3_

- [ ] 5. Checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 6. Implement orchestration and output
  - [ ] 6.1 Implement `organize(folder)` function
    - Call `scan_files` to get file list
    - For each file: categorize, resolve destination, attempt move
    - Catch PermissionError and OSError per file, record in `_errors` list
    - Build and return results dict mapping category names to moved filenames
    - _Requirements: 3.1, 6.1, 6.3_

  - [ ]* 6.2 Write property test for error resilience
    - **Property 8: Error resilience**
    - **Validates: Requirements 6.1, 6.3**

  - [ ] 6.3 Implement `main()` CLI entry point
    - Parse optional command-line argument for folder path using `sys.argv`
    - Default to `get_downloads_folder()` if no argument provided
    - Validate folder exists; print error to stderr and exit with code 1 if not
    - Call `organize()` and print per-file move output
    - Print summary with file counts per category
    - Print "No files found to organize." if no files processed
    - _Requirements: 5.1, 5.2, 5.3, 5.4, 6.2_

  - [ ]* 6.4 Write unit tests for output formatting and summary
    - **Property 6: Summary count accuracy**
    - **Property 7: Per-file output completeness**
    - **Validates: Requirements 5.1, 5.2**

- [ ] 7. Integration and end-to-end validation
  - [ ] 7.1 Wire up `if __name__ == "__main__"` block and verify full pipeline
    - Add script entry point guard calling `main()`
    - Write an integration test that creates a temp directory with mixed files, runs `organize()`, and verifies files are in correct category folders
    - _Requirements: 3.1, 5.1, 5.2, 5.3_

  - [ ]* 7.2 Write property test for file movement correctness
    - **Property 4: File movement correctness**
    - **Validates: Requirements 3.1, 3.3**

- [ ] 8. Final checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP
- Each task references specific requirements for traceability
- Checkpoints ensure incremental validation
- Property tests validate universal correctness properties from the design document
- Unit tests validate specific examples and edge cases
- The script uses only Python standard library (no external dependencies)

## Task Dependency Graph

```json
{
  "waves": [
    { "id": 0, "tasks": ["1.1"] },
    { "id": 1, "tasks": ["1.2", "2.1"] },
    { "id": 2, "tasks": ["2.2", "3.1"] },
    { "id": 3, "tasks": ["3.2", "3.3", "4.1"] },
    { "id": 4, "tasks": ["4.2", "4.3"] },
    { "id": 5, "tasks": ["6.1"] },
    { "id": 6, "tasks": ["6.2", "6.3"] },
    { "id": 7, "tasks": ["6.4", "7.1"] },
    { "id": 8, "tasks": ["7.2"] }
  ]
}
```
