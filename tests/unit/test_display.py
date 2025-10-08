import pytest
from io import StringIO
import sys
from src.display import format_document, display_documents
from src.assemble import Document


class TestFormatDocument:
    def test_format_document_complete(self):
        doc = Document(
            title="Test Speech",
            date="10 May 2025",
            category="speeches",
            content="This is the content of the speech.",
            url="https://example.com/speech.html"
        )
        
        result = format_document(doc)
        
        assert "Test Speech" in result
        assert "10 May 2025" in result
        assert "speeches" in result
        assert "https://example.com/speech.html" in result
        assert "This is the content" in result
        assert "=" * 80 in result
    
    def test_format_document_with_none_values(self):
        doc = Document(
            title="Test",
            date=None,
            category=None,
            content="Content",
            url="https://example.com"
        )
        
        result = format_document(doc)
        
        assert "Test" in result
        assert "Unknown" in result
        assert "Content" in result
    
    def test_format_document_long_content(self):
        long_content = "A" * 600
        doc = Document(
            title="Test",
            date="10 May 2025",
            category="speeches",
            content=long_content,
            url="https://example.com"
        )
        
        result = format_document(doc)
        
        assert long_content in result
        assert "Test" in result
    
    def test_format_document_short_content(self):
        doc = Document(
            title="Test",
            date="10 May 2025",
            category="speeches",
            content="Short",
            url="https://example.com"
        )
        
        result = format_document(doc)
        
        assert "Short" in result


class TestDisplayDocuments:
    def test_display_documents_with_results(self, capsys):
        documents = [
            Document("Doc 1", "10 May 2025", "speeches", "Content 1", "url1"),
            Document("Doc 2", "15 May 2025", "letters", "Content 2", "url2")
        ]
        
        display_documents(documents)
        
        captured = capsys.readouterr()
        assert "Found 2 document(s)" in captured.out
        assert "Doc 1" in captured.out
        assert "Doc 2" in captured.out
        assert "speeches" in captured.out
        assert "letters" in captured.out
    
    def test_display_documents_empty(self, capsys):
        documents = []
        
        display_documents(documents)
        
        captured = capsys.readouterr()
        assert "No documents found" in captured.out
    
    def test_display_documents_single(self, capsys):
        documents = [
            Document("Single Doc", "10 May 2025", "speeches", "Content", "url")
        ]
        
        display_documents(documents)
        
        captured = capsys.readouterr()
        assert "Found 1 document(s)" in captured.out
        assert "Single Doc" in captured.out
