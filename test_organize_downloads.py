"""Integration tests for organize_downloads.py.

Tests the full pipeline: scan -> categorize -> move -> report.
"""

import sys
import tempfile
from io import StringIO
from pathlib import Path

import pytest

from organize_downloads import organize, main


class TestOrganizeIntegration:
    """Integration tests for the organize() function."""

    def test_mixed_files_organized_into_correct_folders(self, tmp_path):
        """Create mixed files and verify they end up in correct category folders."""
        # Create test files of various types
        (tmp_path / "report.pdf").write_text("pdf content")
        (tmp_path / "photo.png").write_text("png content")
        (tmp_path / "song.mp3").write_text("mp3 content")
        (tmp_path / "backup.zip").write_text("zip content")
        (tmp_path / "mystery.xyz").write_text("unknown content")

        results = organize(tmp_path)

        # Verify files moved to correct subfolders
        assert (tmp_path / "Documents" / "report.pdf").exists()
        assert (tmp_path / "Images" / "photo.png").exists()
        assert (tmp_path / "Audio" / "song.mp3").exists()
        assert (tmp_path / "Archives" / "backup.zip").exists()
        assert (tmp_path / "Other" / "mystery.xyz").exists()

        # Verify original files no longer at top level
        assert not (tmp_path / "report.pdf").exists()
        assert not (tmp_path / "photo.png").exists()
        assert not (tmp_path / "song.mp3").exists()
        assert not (tmp_path / "backup.zip").exists()
        assert not (tmp_path / "mystery.xyz").exists()

    def test_results_dict_has_correct_categories_and_filenames(self, tmp_path):
        """Verify the returned dict maps categories to correct filenames."""
        (tmp_path / "report.pdf").write_text("pdf")
        (tmp_path / "notes.txt").write_text("txt")
        (tmp_path / "photo.png").write_text("png")
        (tmp_path / "song.mp3").write_text("mp3")
        (tmp_path / "backup.zip").write_text("zip")
        (tmp_path / "mystery.xyz").write_text("unknown")

        results = organize(tmp_path)

        assert "report.pdf" in results["Documents"]
        assert "notes.txt" in results["Documents"]
        assert "photo.png" in results["Images"]
        assert "song.mp3" in results["Audio"]
        assert "backup.zip" in results["Archives"]
        assert "mystery.xyz" in results["Other"]
        assert results["_errors"] == []

    def test_empty_directory_returns_empty_results(self, tmp_path):
        """An empty directory should return only the _errors key with no files moved."""
        results = organize(tmp_path)

        # Only _errors key should be present, and it should be empty
        assert results == {"_errors": []}

    def test_hidden_files_are_skipped(self, tmp_path):
        """Hidden files (starting with .) should not be organized."""
        (tmp_path / ".hidden_file.pdf").write_text("hidden")
        (tmp_path / "visible.pdf").write_text("visible")

        results = organize(tmp_path)

        assert "visible.pdf" in results.get("Documents", [])
        assert ".hidden_file.pdf" not in results.get("Documents", [])
        # Hidden file should remain untouched at top level
        assert (tmp_path / ".hidden_file.pdf").exists()

    def test_directories_are_not_moved(self, tmp_path):
        """Subdirectories should not be processed as files."""
        (tmp_path / "subdir").mkdir()
        (tmp_path / "file.pdf").write_text("content")

        results = organize(tmp_path)

        assert (tmp_path / "subdir").is_dir()
        assert "file.pdf" in results["Documents"]


class TestCLIOutput:
    """Tests for the CLI output format."""

    def test_per_file_move_output(self, tmp_path, capsys):
        """Verify per-file output format: 'Moved: filename -> Category/'."""
        (tmp_path / "report.pdf").write_text("pdf")
        (tmp_path / "photo.png").write_text("png")

        sys.argv = ["organize_downloads.py", str(tmp_path)]
        main()

        captured = capsys.readouterr()
        assert "Moved: report.pdf -> Documents/" in captured.out
        assert "Moved: photo.png -> Images/" in captured.out

    def test_summary_output(self, tmp_path, capsys):
        """Verify summary section is printed with correct counts."""
        (tmp_path / "a.pdf").write_text("pdf")
        (tmp_path / "b.pdf").write_text("pdf")
        (tmp_path / "c.png").write_text("png")

        sys.argv = ["organize_downloads.py", str(tmp_path)]
        main()

        captured = capsys.readouterr()
        assert "--- Summary ---" in captured.out
        assert "Documents: 2 file(s)" in captured.out
        assert "Images: 1 file(s)" in captured.out
        assert "Total: 3 file(s) moved" in captured.out

    def test_empty_directory_message(self, tmp_path, capsys):
        """Verify 'No files found to organize.' is printed for empty directories."""
        sys.argv = ["organize_downloads.py", str(tmp_path)]
        main()

        captured = capsys.readouterr()
        assert "No files found to organize." in captured.out

    def test_invalid_directory_error(self, tmp_path, capsys):
        """Verify error message and exit code 1 for non-existent directory."""
        fake_path = str(tmp_path / "nonexistent")
        sys.argv = ["organize_downloads.py", fake_path]

        with pytest.raises(SystemExit) as exc_info:
            main()

        assert exc_info.value.code == 1
        captured = capsys.readouterr()
        assert "Error:" in captured.err
        assert "is not a valid directory" in captured.err
