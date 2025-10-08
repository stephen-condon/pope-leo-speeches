import pytest
import argparse
from unittest.mock import patch, Mock
from cli.main import (
    validate_date,
    validate_limit,
    validate_category,
    main
)


class TestValidateDate:
    def test_validate_date_valid(self):
        result = validate_date("05-10-2025")
        assert result == "05-10-2025"
    
    def test_validate_date_invalid_format(self):
        with pytest.raises(argparse.ArgumentTypeError, match="Invalid date format"):
            validate_date("2025-05-10")
    
    def test_validate_date_invalid_date(self):
        with pytest.raises(argparse.ArgumentTypeError, match="Invalid date format"):
            validate_date("13-35-2025")
    
    def test_validate_date_wrong_separator(self):
        with pytest.raises(argparse.ArgumentTypeError, match="Invalid date format"):
            validate_date("05/10/2025")


class TestValidateLimit:
    def test_validate_limit_valid(self):
        result = validate_limit("5")
        assert result == 5
    
    def test_validate_limit_large_number(self):
        result = validate_limit("100")
        assert result == 100
    
    def test_validate_limit_zero(self):
        with pytest.raises(argparse.ArgumentTypeError, match="Limit must be a positive integer"):
            validate_limit("0")
    
    def test_validate_limit_negative(self):
        with pytest.raises(argparse.ArgumentTypeError, match="Limit must be a positive integer"):
            validate_limit("-5")
    
    def test_validate_limit_non_integer(self):
        with pytest.raises(argparse.ArgumentTypeError, match="Limit must be a positive integer"):
            validate_limit("five")
    
    def test_validate_limit_float(self):
        with pytest.raises(argparse.ArgumentTypeError, match="Limit must be a positive integer"):
            validate_limit("5.5")


class TestValidateCategory:
    def test_validate_category_valid_speeches(self):
        result = validate_category("speeches")
        assert result == "speeches"
    
    def test_validate_category_valid_letters(self):
        result = validate_category("letters")
        assert result == "letters"
    
    def test_validate_category_invalid(self):
        with pytest.raises(argparse.ArgumentTypeError, match="Invalid category"):
            validate_category("invalid_category")
    
    def test_validate_category_case_sensitive(self):
        with pytest.raises(argparse.ArgumentTypeError, match="Invalid category"):
            validate_category("SPEECHES")


class TestMain:
    @patch('cli.main.display_documents')
    @patch('cli.main.fetch_all_documents')
    def test_main_default(self, mock_fetch, mock_display):
        mock_fetch.return_value = ([
            {
                'title': 'Test Doc',
                'date': '10 May 2025',
                'category': 'speeches',
                'content': 'Content',
                'url': 'https://example.com'
            }
        ], False)
        
        with patch('sys.argv', ['main.py']):
            main()
        
        mock_fetch.assert_called_once()
        mock_display.assert_called_once()
    
    @patch('cli.main.display_documents')
    @patch('cli.main.fetch_all_documents')
    def test_main_with_date(self, mock_fetch, mock_display):
        mock_fetch.return_value = ([
            {
                'title': 'Test Doc',
                'date': '05-10-2025',
                'category': 'speeches',
                'content': 'Content',
                'url': 'https://example.com'
            }
        ], False)
        
        with patch('sys.argv', ['main.py', '--date', '05-10-2025']):
            main()
        
        mock_fetch.assert_called_once()
        mock_display.assert_called_once()
    
    @patch('cli.main.display_documents')
    @patch('cli.main.fetch_all_documents')
    def test_main_with_category(self, mock_fetch, mock_display):
        mock_fetch.return_value = ([
            {
                'title': 'Test Doc',
                'date': '10 May 2025',
                'category': 'speeches',
                'content': 'Content',
                'url': 'https://example.com'
            }
        ], False)
        
        with patch('sys.argv', ['main.py', '--category', 'speeches']):
            main()
        
        mock_fetch.assert_called_once_with(category='speeches', target_date=None)
        mock_display.assert_called_once()
    
    @patch('cli.main.display_documents')
    @patch('cli.main.fetch_all_documents')
    def test_main_with_limit(self, mock_fetch, mock_display):
        mock_fetch.return_value = ([
            {
                'title': f'Doc {i}',
                'date': '10 May 2025',
                'category': 'speeches',
                'content': 'Content',
                'url': f'https://example.com/{i}'
            }
            for i in range(10)
        ], False)
        
        with patch('sys.argv', ['main.py', '--limit', '3']):
            main()
        
        mock_fetch.assert_called_once()
        call_args = mock_display.call_args[0][0]
        assert len(call_args) == 3
    
    @patch('cli.main.fetch_all_documents')
    def test_main_error_handling(self, mock_fetch):
        mock_fetch.side_effect = Exception("Network error")
        
        with patch('sys.argv', ['main.py']):
            with pytest.raises(SystemExit):
                main()
