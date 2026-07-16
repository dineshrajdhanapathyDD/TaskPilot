# Requirements Document

## Introduction

A Python script that organizes files in a user's Downloads folder by categorizing them into subfolders based on file extension. The script runs on-demand (not as a persistent watcher), processes all files currently in the Downloads folder, and moves them into categorized subfolders within the same Downloads directory.

## Glossary

- **Organizer**: The Python script responsible for scanning, categorizing, and moving files
- **Downloads_Folder**: The root downloads directory to be organized (e.g., `~/Downloads`)
- **Category_Folder**: A subfolder within the Downloads_Folder where files of a specific category are moved (e.g., `~/Downloads/Images/`)
- **Extension_Map**: A predefined mapping of file extensions to category names
- **Unknown_Category**: A designated category folder for files whose extensions are not present in the Extension_Map

## Requirements

### Requirement 1: File Scanning

**User Story:** As a user, I want the script to find all files in my Downloads folder, so that every file is considered for organization.

#### Acceptance Criteria

1. WHEN the Organizer is executed, THE Organizer SHALL scan all files in the top level of the Downloads_Folder.
2. WHILE scanning, THE Organizer SHALL ignore directories and only process regular files.
3. WHILE scanning, THE Organizer SHALL ignore hidden files (files whose name begins with a dot).

### Requirement 2: Extension-Based Categorization

**User Story:** As a user, I want files to be categorized by their extension, so that similar file types are grouped together.

#### Acceptance Criteria

1. THE Organizer SHALL maintain an Extension_Map that maps file extensions to category names with at least the following categories:
   - Documents: `.pdf`, `.doc`, `.docx`, `.txt`, `.odt`, `.rtf`, `.xls`, `.xlsx`, `.ppt`, `.pptx`, `.csv`
   - Images: `.jpg`, `.jpeg`, `.png`, `.gif`, `.bmp`, `.svg`, `.webp`, `.tiff`
   - Videos: `.mp4`, `.avi`, `.mkv`, `.mov`, `.wmv`, `.flv`
   - Audio: `.mp3`, `.wav`, `.flac`, `.aac`, `.ogg`, `.wma`
   - Archives: `.zip`, `.rar`, `.7z`, `.tar`, `.gz`, `.bz2`
   - Code: `.py`, `.js`, `.ts`, `.html`, `.css`, `.java`, `.c`, `.cpp`, `.go`, `.rs`
   - Executables: `.exe`, `.msi`, `.dmg`, `.app`, `.deb`, `.rpm`
2. WHEN a file has an extension present in the Extension_Map, THE Organizer SHALL assign that file to the corresponding category.
3. WHEN a file has an extension not present in the Extension_Map, THE Organizer SHALL assign that file to the Unknown_Category folder named "Other".
4. WHEN determining a file's extension, THE Organizer SHALL perform case-insensitive matching (e.g., `.PDF` and `.pdf` map to the same category).

### Requirement 3: File Movement

**User Story:** As a user, I want categorized files moved into the appropriate subfolders, so that my Downloads folder is organized.

#### Acceptance Criteria

1. WHEN a file is assigned to a category, THE Organizer SHALL move the file into the corresponding Category_Folder within the Downloads_Folder.
2. IF a Category_Folder does not exist, THEN THE Organizer SHALL create the Category_Folder before moving the file.
3. THE Organizer SHALL preserve the original filename when moving a file to the Category_Folder.

### Requirement 4: Duplicate Filename Handling

**User Story:** As a user, I want the script to handle duplicate filenames gracefully, so that no files are overwritten or lost.

#### Acceptance Criteria

1. IF a file with the same name already exists in the destination Category_Folder, THEN THE Organizer SHALL rename the file by appending a numeric suffix in the format `filename (N).ext` where N is the lowest positive integer that produces a unique name.
2. THE Organizer SHALL preserve the original file extension when appending the numeric suffix.

### Requirement 5: Execution and Output

**User Story:** As a user, I want to run the script on-demand and see what it did, so that I know my files were organized correctly.

#### Acceptance Criteria

1. WHEN the Organizer completes execution, THE Organizer SHALL print a summary to standard output listing the number of files moved per category.
2. WHEN the Organizer moves a file, THE Organizer SHALL print the source filename and destination Category_Folder to standard output.
3. IF the Downloads_Folder contains no files to organize, THEN THE Organizer SHALL print a message indicating no files were found to organize.
4. THE Organizer SHALL accept an optional command-line argument to specify the Downloads_Folder path, defaulting to the user's system Downloads directory if not provided.

### Requirement 6: Error Handling

**User Story:** As a user, I want the script to handle errors gracefully, so that one problematic file does not prevent the rest from being organized.

#### Acceptance Criteria

1. IF a file cannot be moved due to a permission error, THEN THE Organizer SHALL log a warning message identifying the file and continue processing remaining files.
2. IF the specified Downloads_Folder does not exist, THEN THE Organizer SHALL print an error message and exit with a non-zero exit code.
3. IF a file is currently in use or locked, THEN THE Organizer SHALL skip that file, log a warning, and continue processing remaining files.
