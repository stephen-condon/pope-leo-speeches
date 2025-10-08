import pytest
import subprocess
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).parent.parent.parent
CLI_PATH = PROJECT_ROOT / "cli" / "main.py"


pytestmark = pytest.mark.skipif(True, reason="E2E tests require network access and are slow")


class TestE2E:
    def test_run_without_flags(self):
        result = subprocess.run(
            [sys.executable, str(CLI_PATH)],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        assert result.returncode == 0 or "documents" in result.stdout.lower()
    
    def test_run_with_date_filter(self):
        result = subprocess.run(
            [sys.executable, str(CLI_PATH), "--date", "05-10-2025"],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        assert result.returncode == 0 or "documents" in result.stdout.lower()
    
    def test_run_with_category_filter(self):
        result = subprocess.run(
            [sys.executable, str(CLI_PATH), "--category", "speeches"],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        assert result.returncode == 0 or "documents" in result.stdout.lower()
    
    def test_run_with_single_result_limit(self):
        result = subprocess.run(
            [sys.executable, str(CLI_PATH), "--limit", "1"],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        assert result.returncode == 0 or "documents" in result.stdout.lower()
    
    def test_run_with_invalid_date(self):
        result = subprocess.run(
            [sys.executable, str(CLI_PATH), "--date", "2025-05-10"],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        assert result.returncode != 0
        assert "Invalid date format" in result.stderr
    
    def test_run_with_invalid_limit(self):
        result = subprocess.run(
            [sys.executable, str(CLI_PATH), "--limit", "0"],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        assert result.returncode != 0
        assert "positive integer" in result.stderr
    
    def test_run_with_invalid_category(self):
        result = subprocess.run(
            [sys.executable, str(CLI_PATH), "--category", "invalid"],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        assert result.returncode != 0
        assert "invalid choice" in result.stderr.lower()
    
    def test_run_with_all_filters(self):
        result = subprocess.run(
            [
                sys.executable, 
                str(CLI_PATH),
                "--date", "05-10-2025",
                "--category", "speeches",
                "--limit", "2"
            ],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        assert result.returncode == 0 or "documents" in result.stdout.lower()
