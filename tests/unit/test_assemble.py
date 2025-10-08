import pytest
from datetime import datetime
from src.assemble import (
    Document,
    CategoryEnum,
    build_documents,
    filter_by_date,
    filter_by_category,
    limit_results,
    sort_by_date
)


class TestDocument:
    def test_document_creation(self):
        doc = Document(
            title="Test Title",
            date="Saturday, 10 May 2025",
            category="speeches",
            content="Test content",
            url="https://example.com"
        )
        
        assert doc.title == "Test Title"
        assert doc.date == "Saturday, 10 May 2025"
        assert doc.category == "speeches"
        assert doc.content == "Test content"
        assert doc.url == "https://example.com"
    
    def test_parsed_date_valid(self):
        doc = Document(
            title="Test",
            date="Saturday, 10 May 2025",
            category="speeches",
            content="Content",
            url="https://example.com"
        )
        
        parsed = doc.parsed_date
        assert isinstance(parsed, datetime)
        assert parsed.day == 10
        assert parsed.month == 5
        assert parsed.year == 2025
    
    def test_parsed_date_alternative_format(self):
        doc = Document(
            title="Test",
            date="10 May 2025",
            category="speeches",
            content="Content",
            url="https://example.com"
        )
        
        parsed = doc.parsed_date
        assert isinstance(parsed, datetime)
        assert parsed.day == 10
    
    def test_parsed_date_mm_dd_yyyy_format(self):
        doc = Document(
            title="Test",
            date="05-10-2025",
            category="speeches",
            content="Content",
            url="https://example.com"
        )
        
        parsed = doc.parsed_date
        assert isinstance(parsed, datetime)
        assert parsed.month == 5
        assert parsed.day == 10
    
    def test_parsed_date_invalid(self):
        doc = Document(
            title="Test",
            date="Invalid date",
            category="speeches",
            content="Content",
            url="https://example.com"
        )
        
        assert doc.parsed_date is None
    
    def test_parsed_date_none(self):
        doc = Document(
            title="Test",
            date=None,
            category="speeches",
            content="Content",
            url="https://example.com"
        )
        
        assert doc.parsed_date is None


class TestBuildDocuments:
    def test_build_documents_success(self):
        raw_data = [
            {
                'title': 'Doc 1',
                'date': '10 May 2025',
                'category': 'speeches',
                'content': 'Content 1',
                'url': 'https://example.com/1'
            },
            {
                'title': 'Doc 2',
                'date': '15 May 2025',
                'category': 'letters',
                'content': 'Content 2',
                'url': 'https://example.com/2'
            }
        ]
        
        result = build_documents(raw_data)
        
        assert len(result) == 2
        assert isinstance(result[0], Document)
        assert result[0].title == 'Doc 1'
        assert result[1].title == 'Doc 2'
    
    def test_build_documents_empty(self):
        result = build_documents([])
        
        assert result == []
    
    def test_build_documents_missing_fields(self):
        raw_data = [{'title': 'Doc 1'}]
        
        result = build_documents(raw_data)
        
        assert len(result) == 1
        assert result[0].title == 'Doc 1'
        assert result[0].date is None


class TestFilterByDate:
    def test_filter_by_date_success(self):
        documents = [
            Document("Doc 1", "05-10-2025", "speeches", "Content", "url1"),
            Document("Doc 2", "05-15-2025", "letters", "Content", "url2"),
            Document("Doc 3", "05-10-2025", "homilies", "Content", "url3")
        ]
        
        result = filter_by_date(documents, "05-10-2025")
        
        assert len(result) == 2
        assert result[0].title == "Doc 1"
        assert result[1].title == "Doc 3"
    
    def test_filter_by_date_no_matches(self):
        documents = [
            Document("Doc 1", "05-10-2025", "speeches", "Content", "url1")
        ]
        
        result = filter_by_date(documents, "06-01-2025")
        
        assert len(result) == 0
    
    def test_filter_by_date_invalid_format(self):
        documents = []
        
        with pytest.raises(ValueError, match="Invalid date format"):
            filter_by_date(documents, "2025-05-10")
    
    def test_filter_by_date_invalid_date(self):
        documents = []
        
        with pytest.raises(ValueError, match="Invalid date format"):
            filter_by_date(documents, "13-35-2025")


class TestFilterByCategory:
    def test_filter_by_category_success(self):
        documents = [
            Document("Doc 1", "05-10-2025", "speeches", "Content", "url1"),
            Document("Doc 2", "05-15-2025", "letters", "Content", "url2"),
            Document("Doc 3", "05-20-2025", "speeches", "Content", "url3")
        ]
        
        result = filter_by_category(documents, "speeches")
        
        assert len(result) == 2
        assert result[0].category == "speeches"
        assert result[1].category == "speeches"
    
    def test_filter_by_category_no_matches(self):
        documents = [
            Document("Doc 1", "05-10-2025", "speeches", "Content", "url1")
        ]
        
        result = filter_by_category(documents, "letters")
        
        assert len(result) == 0
    
    def test_filter_by_category_invalid(self):
        documents = []
        
        with pytest.raises(ValueError, match="Invalid category"):
            filter_by_category(documents, "invalid_category")


class TestLimitResults:
    def test_limit_results_success(self):
        documents = [
            Document(f"Doc {i}", None, "speeches", "Content", f"url{i}")
            for i in range(10)
        ]
        
        result = limit_results(documents, 5)
        
        assert len(result) == 5
        assert result[0].title == "Doc 0"
        assert result[4].title == "Doc 4"
    
    def test_limit_results_greater_than_list(self):
        documents = [
            Document("Doc 1", None, "speeches", "Content", "url1"),
            Document("Doc 2", None, "speeches", "Content", "url2")
        ]
        
        result = limit_results(documents, 10)
        
        assert len(result) == 2
    
    def test_limit_results_invalid_zero(self):
        documents = []
        
        with pytest.raises(ValueError, match="Limit must be a positive integer"):
            limit_results(documents, 0)
    
    def test_limit_results_invalid_negative(self):
        documents = []
        
        with pytest.raises(ValueError, match="Limit must be a positive integer"):
            limit_results(documents, -5)
    
    def test_limit_results_invalid_type(self):
        documents = []
        
        with pytest.raises(ValueError, match="Limit must be a positive integer"):
            limit_results(documents, "five")


class TestSortByDate:
    def test_sort_by_date_descending(self):
        documents = [
            Document("Doc 1", "05-10-2025", "speeches", "Content", "url1"),
            Document("Doc 2", "05-15-2025", "speeches", "Content", "url2"),
            Document("Doc 3", "05-05-2025", "speeches", "Content", "url3")
        ]
        
        result = sort_by_date(documents, descending=True)
        
        assert result[0].title == "Doc 2"
        assert result[1].title == "Doc 1"
        assert result[2].title == "Doc 3"
    
    def test_sort_by_date_ascending(self):
        documents = [
            Document("Doc 1", "05-10-2025", "speeches", "Content", "url1"),
            Document("Doc 2", "05-15-2025", "speeches", "Content", "url2"),
            Document("Doc 3", "05-05-2025", "speeches", "Content", "url3")
        ]
        
        result = sort_by_date(documents, descending=False)
        
        assert result[0].title == "Doc 3"
        assert result[1].title == "Doc 1"
        assert result[2].title == "Doc 2"
    
    def test_sort_by_date_with_undated(self):
        documents = [
            Document("Doc 1", "05-10-2025", "speeches", "Content", "url1"),
            Document("Doc 2", None, "speeches", "Content", "url2"),
            Document("Doc 3", "05-15-2025", "speeches", "Content", "url3")
        ]
        
        result = sort_by_date(documents, descending=True)
        
        assert result[0].title == "Doc 3"
        assert result[1].title == "Doc 1"
        assert result[2].title == "Doc 2"


class TestCategoryEnum:
    def test_category_enum_values(self):
        assert CategoryEnum.SPEECHES.value == "speeches"
        assert CategoryEnum.LETTERS.value == "letters"
        assert CategoryEnum.HOMILIES.value == "homilies"
        assert CategoryEnum.AUDIENCES.value == "audiences"
        assert CategoryEnum.MESSAGES.value == "messages"
        assert CategoryEnum.APOSTOLIC_LETTERS.value == "apostolic_letters"
        assert CategoryEnum.MOTU_PROPRIO.value == "motu_proprio"
