#!/usr/bin/env python3
"""
Unit and integration tests for TASK_1074 CLI.

Tests cover:
  - Valid input scenarios
  - Invalid inputs (missing fields, bad types)
  - Edge cases (empty list, single item)
  - Integration test calling the CLI
"""

from __future__ import annotations
import json
import os
import subprocess
import sys
from typing import Any, Dict, List

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import pytest  # noqa: E402
from main import validate_item, process_file, main  # noqa: E402


class TestValidateItem:
    """Unit tests for validate_item function."""

    def test_valid_item(self) -> None:
        """Test validation passes for valid item."""
        item = {"id": 1, "name": "test", "value": 10.5}
        validate_item(item)  # Should not raise

    def test_valid_item_with_int_value(self) -> None:
        """Test validation passes for item with integer value."""
        item = {"id": 2, "name": "item2", "value": 20}
        validate_item(item)  # Should not raise

    def test_missing_id_field(self) -> None:
        """Test validation fails when id field is missing."""
        item = {"name": "test", "value": 10.5}
        with pytest.raises(ValueError, match="missing field 'id'"):
            validate_item(item)

    def test_missing_name_field(self) -> None:
        """Test validation fails when name field is missing."""
        item = {"id": 1, "value": 10.5}
        with pytest.raises(ValueError, match="missing field 'name'"):
            validate_item(item)

    def test_missing_value_field(self) -> None:
        """Test validation fails when value field is missing."""
        item = {"id": 1, "name": "test"}
        with pytest.raises(ValueError, match="missing field 'value'"):
            validate_item(item)

    def test_id_not_int(self) -> None:
        """Test validation fails when id is not an integer."""
        item = {"id": "1", "name": "test", "value": 10.5}
        with pytest.raises(ValueError, match="field 'id' must be int"):
            validate_item(item)

    def test_id_float(self) -> None:
        """Test validation fails when id is a float."""
        item = {"id": 1.5, "name": "test", "value": 10.5}
        with pytest.raises(ValueError, match="field 'id' must be int"):
            validate_item(item)

    def test_name_not_string(self) -> None:
        """Test validation fails when name is not a string."""
        item = {"id": 1, "name": 123, "value": 10.5}
        with pytest.raises(ValueError, match="field 'name' must be a non-empty string"):
            validate_item(item)

    def test_name_empty_string(self) -> None:
        """Test validation fails when name is empty string."""
        item = {"id": 1, "name": "", "value": 10.5}
        with pytest.raises(ValueError, match="field 'name' must be a non-empty string"):
            validate_item(item)

    def test_name_whitespace_only(self) -> None:
        """Test validation fails when name is whitespace only."""
        item = {"id": 1, "name": "   ", "value": 10.5}
        with pytest.raises(ValueError, match="field 'name' must be a non-empty string"):
            validate_item(item)

    def test_value_not_number(self) -> None:
        """Test validation fails when value is not a number."""
        item = {"id": 1, "name": "test", "value": "10.5"}
        with pytest.raises(ValueError, match="field 'value' must be a number"):
            validate_item(item)

    def test_item_not_dict(self) -> None:
        """Test validation fails when item is not a dictionary."""
        with pytest.raises(ValueError, match="item must be an object"):
            validate_item([1, 2, 3])


class TestProcessFile:
    """Unit tests for process_file function."""

    def test_valid_input(self, tmp_path) -> None:
        """Test processing valid input file."""
        data = [
            {"id": 1, "name": "item1", "value": 10.5},
            {"id": 2, "name": "item2", "value": 20.3},
            {"id": 3, "name": "item3", "value": 15.2}
        ]
        input_file = tmp_path / "input.json"
        input_file.write_text(json.dumps(data))

        result = process_file(str(input_file))

        assert result["count"] == 3
        assert result["total_value"] == 46.0
        assert abs(result["avg_value"] - 15.333333333333334) < 0.0001

    def test_single_item(self, tmp_path) -> None:
        """Test processing file with single item."""
        data = [{"id": 1, "name": "only", "value": 42.0}]
        input_file = tmp_path / "input.json"
        input_file.write_text(json.dumps(data))

        result = process_file(str(input_file))

        assert result["count"] == 1
        assert result["total_value"] == 42.0
        assert result["avg_value"] == 42.0

    def test_empty_list(self, tmp_path) -> None:
        """Test processing empty list."""
        data: List[Dict[str, Any]] = []
        input_file = tmp_path / "input.json"
        input_file.write_text(json.dumps(data))

        result = process_file(str(input_file))

        assert result["count"] == 0
        assert result["total_value"] == 0.0
        assert result["avg_value"] == 0.0

    def test_not_a_list(self, tmp_path) -> None:
        """Test error when input is not a list."""
        data = {"id": 1, "name": "test", "value": 10.5}
        input_file = tmp_path / "input.json"
        input_file.write_text(json.dumps(data))

        with pytest.raises(ValueError, match="input JSON must be a list"):
            process_file(str(input_file))

    def test_invalid_item_in_list(self, tmp_path) -> None:
        """Test error when list contains invalid item."""
        data = [
            {"id": 1, "name": "valid", "value": 10.5},
            {"id": 2, "name": "", "value": 20.3}  # Invalid: empty name
        ]
        input_file = tmp_path / "input.json"
        input_file.write_text(json.dumps(data))

        with pytest.raises(ValueError, match="field 'name' must be a non-empty string"):
            process_file(str(input_file))

    def test_file_not_found(self) -> None:
        """Test error when file does not exist."""
        with pytest.raises(FileNotFoundError):
            process_file("/nonexistent/file.json")

    def test_invalid_json(self, tmp_path) -> None:
        """Test error when file contains invalid JSON."""
        input_file = tmp_path / "input.json"
        input_file.write_text("{invalid json}")

        with pytest.raises(json.JSONDecodeError):
            process_file(str(input_file))


class TestMain:
    """Unit tests for main CLI function."""

    def test_main_valid_input(self, tmp_path, capsys) -> None:
        """Test main function with valid input."""
        data = [
            {"id": 1, "name": "item1", "value": 10.0},
            {"id": 2, "name": "item2", "value": 20.0}
        ]
        input_file = tmp_path / "input.json"
        input_file.write_text(json.dumps(data))

        exit_code = main(["process", "--input", str(input_file)])

        assert exit_code == 0
        captured = capsys.readouterr()
        output = json.loads(captured.out)
        assert output["count"] == 2
        assert output["total_value"] == 30.0
        assert output["avg_value"] == 15.0

    def test_main_short_option(self, tmp_path, capsys) -> None:
        """Test main function with -i short option."""
        data = [{"id": 1, "name": "test", "value": 5.5}]
        input_file = tmp_path / "input.json"
        input_file.write_text(json.dumps(data))

        exit_code = main(["process", "-i", str(input_file)])

        assert exit_code == 0
        captured = capsys.readouterr()
        output = json.loads(captured.out)
        assert output["count"] == 1

    def test_main_error_handling(self, capsys) -> None:
        """Test main function error handling."""
        exit_code = main(["process", "--input", "/nonexistent.json"])

        assert exit_code == 1
        captured = capsys.readouterr()
        assert "Error:" in captured.err


class TestIntegration:
    """Integration tests calling the CLI as a subprocess."""

    def test_cli_valid_input(self, tmp_path) -> None:
        """Test CLI end-to-end with valid input."""
        data = [
            {"id": 1, "name": "alpha", "value": 100.5},
            {"id": 2, "name": "beta", "value": 200.3},
            {"id": 3, "name": "gamma", "value": 50.2}
        ]
        input_file = tmp_path / "test_input.json"
        input_file.write_text(json.dumps(data))

        # Get the path to main.py
        main_py = os.path.join(
            os.path.dirname(__file__), "..", "src", "main.py"
        )

        result = subprocess.run(
            [sys.executable, main_py, "process", "--input", str(input_file)],
            capture_output=True,
            text=True
        )

        assert result.returncode == 0
        output = json.loads(result.stdout)
        assert output["count"] == 3
        assert output["total_value"] == 351.0
        assert abs(output["avg_value"] - 117.0) < 0.0001

    def test_cli_invalid_input(self, tmp_path) -> None:
        """Test CLI with invalid input returns error."""
        data = [{"id": "invalid", "name": "test", "value": 10}]
        input_file = tmp_path / "invalid.json"
        input_file.write_text(json.dumps(data))

        main_py = os.path.join(
            os.path.dirname(__file__), "..", "src", "main.py"
        )

        result = subprocess.run(
            [sys.executable, main_py, "process", "--input", str(input_file)],
            capture_output=True,
            text=True
        )

        assert result.returncode == 1
        assert "Error:" in result.stderr

    def test_cli_help(self) -> None:
        """Test CLI help message."""
        main_py = os.path.join(
            os.path.dirname(__file__), "..", "src", "main.py"
        )

        result = subprocess.run(
            [sys.executable, main_py, "process", "--help"],
            capture_output=True,
            text=True
        )

        assert result.returncode == 0
        assert "process" in result.stdout
        assert "--input" in result.stdout
