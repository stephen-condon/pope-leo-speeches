import pytest
from unittest.mock import Mock, patch, MagicMock
from src.query import (
    fetch_category_index,
    fetch_document_content,
    parse_document_metadata,
    extract_document_links,
    fetch_all_documents,
    VALID_CATEGORIES
)


class TestFetchCategoryIndex:
    @patch('src.query.requests.get')
    def test_fetch_category_index_success(self, mock_get):
        mock_response = Mock()
        mock_response.text = "<html>Test content</html>"
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response
        
        result = fetch_category_index("speeches", year=2025, month="may")
        
        assert result == "<html>Test content</html>"
        mock_get.assert_called_once_with(
            "https://www.vatican.va/content/leo-xiv/en/speeches/2025/may.index.html",
            timeout=10
        )
    
    def test_fetch_category_index_invalid_category(self):
        with pytest.raises(ValueError, match="Invalid category"):
            fetch_category_index("invalid_category")
    
    @patch('src.query.requests.get')
    def test_fetch_category_index_year_only(self, mock_get):
        mock_response = Mock()
        mock_response.text = "<html>Content</html>"
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response
        
        result = fetch_category_index("letters", year=2025)
        
        mock_get.assert_called_once_with(
            "https://www.vatican.va/content/leo-xiv/en/letters/2025.index.html",
            timeout=10
        )
    
    @patch('src.query.requests.get')
    def test_fetch_category_index_no_year(self, mock_get):
        mock_response = Mock()
        mock_response.text = "<html>Content</html>"
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response
        
        result = fetch_category_index("homilies")
        
        mock_get.assert_called_once_with(
            "https://www.vatican.va/content/leo-xiv/en/homilies.index.html",
            timeout=10
        )


class TestFetchDocumentContent:
    @patch('src.query.requests.get')
    def test_fetch_document_content_success(self, mock_get):
        mock_response = Mock()
        mock_response.text = "<html>Document content</html>"
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response
        
        result = fetch_document_content("https://example.com/doc.html")
        
        assert result == "<html>Document content</html>"
        mock_get.assert_called_once_with("https://example.com/doc.html", timeout=10)


class TestParseDocumentMetadata:
    def test_parse_document_metadata_complete(self):
        html = """
        <html>
            <head><title>Test Speech Title</title></head>
            <body>
                <a href="/content/leo-xiv/en/speeches/2025.index.html">Speeches</a>
                <p>Saturday, 10 May 2025</p>
                <p>This is the speech content that is long enough to be included in the parsed output. It needs to be over one hundred characters to pass the length filter that removes navigation and other short text elements from the page.</p>
            </body>
        </html>
        """
        url = "https://www.vatican.va/test.html"
        
        result = parse_document_metadata(html, url)
        
        assert result['title'] == "Test Speech Title"
        assert "May" in result['date']
        assert result['category'] == "speeches"
        assert "speech content" in result['content']
        assert result['url'] == url
    
    def test_parse_document_metadata_minimal(self):
        html = "<html><body></body></html>"
        url = "https://example.com"
        
        result = parse_document_metadata(html, url)
        
        assert result['title'] == "Untitled"
        assert result['url'] == url


class TestExtractDocumentLinks:
    def test_extract_document_links(self):
        html = """
        <html>
            <body>
                <a href="/content/leo-xiv/en/speeches/2025/documents/doc1.html">Doc 1</a>
                <a href="https://www.vatican.va/content/leo-xiv/en/letters/2025/documents/doc2.html">Doc 2</a>
                <a href="relative/path.html">Doc 3</a>
                <a href="/other/link">Other</a>
            </body>
        </html>
        """
        
        result, has_non_english = extract_document_links(html)
        
        assert len(result) > 0
        assert any("doc1.html" in link for link in result)
        assert any("doc2.html" in link for link in result)
        assert has_non_english is False
    
    def test_extract_document_links_empty(self):
        html = "<html><body></body></html>"
        
        result, has_non_english = extract_document_links(html)
        
        assert isinstance(result, list)
        assert has_non_english is False


class TestFetchAllDocuments:
    @patch('src.query.fetch_document_content')
    @patch('src.query.extract_document_links')
    @patch('src.query.fetch_category_index')
    def test_fetch_all_documents_with_category(self, mock_fetch_index, mock_extract_links, mock_fetch_doc):
        mock_fetch_index.return_value = "<html>Index page</html>"
        mock_extract_links.return_value = (["https://example.com/doc1.html"], False)
        mock_fetch_doc.return_value = """
        <html>
            <head><title>Test Doc</title></head>
            <body>
                <a href="/speeches/">Speeches</a>
                <p>Monday, 15 May 2025</p>
                <div class="content">Content here</div>
            </body>
        </html>
        """
        
        result, has_non_english = fetch_all_documents(category="speeches")
        
        assert len(result) > 0
        assert result[0]['title'] == "Test Doc"
        assert has_non_english is False
    
    @patch('src.query.fetch_category_index')
    def test_fetch_all_documents_handles_errors(self, mock_fetch_index):
        mock_fetch_index.side_effect = Exception("Network error")
        
        result, has_non_english = fetch_all_documents(category="speeches")
        
        assert isinstance(result, list)
