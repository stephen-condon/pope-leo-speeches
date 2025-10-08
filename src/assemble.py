from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional
from enum import Enum


class CategoryEnum(str, Enum):
    SPEECHES = "speeches"
    LETTERS = "letters"
    HOMILIES = "homilies"
    AUDIENCES = "audiences"
    MESSAGES = "messages"
    APOSTOLIC_LETTERS = "apostolic_letters"
    MOTU_PROPRIO = "motu_proprio"


@dataclass
class Document:
    title: str
    date: Optional[str]
    category: Optional[str]
    content: str
    url: str
    
    @property
    def parsed_date(self) -> Optional[datetime]:
        if not self.date:
            return None
        
        date_formats = [
            "%A, %d %B %Y",
            "%d %B %Y",
            "%B %d, %Y",
            "%m-%d-%Y"
        ]
        
        for fmt in date_formats:
            try:
                return datetime.strptime(self.date, fmt)
            except ValueError:
                continue
        
        return None


def build_documents(raw_data: List[dict]) -> List[Document]:
    documents = []
    for data in raw_data:
        doc = Document(
            title=data.get('title', 'Untitled'),
            date=data.get('date'),
            category=data.get('category'),
            content=data.get('content', ''),
            url=data.get('url', '')
        )
        documents.append(doc)
    return documents


def filter_by_date(documents: List[Document], target_date: str) -> List[Document]:
    try:
        target = datetime.strptime(target_date, "%m-%d-%Y")
    except ValueError:
        raise ValueError(f"Invalid date format: {target_date}. Expected MM-DD-YYYY")
    
    filtered = []
    for doc in documents:
        if doc.parsed_date and doc.parsed_date.date() == target.date():
            filtered.append(doc)
    
    return filtered


def filter_by_category(documents: List[Document], category: str) -> List[Document]:
    if category not in [c.value for c in CategoryEnum]:
        raise ValueError(f"Invalid category: {category}. Must be one of {[c.value for c in CategoryEnum]}")
    
    return [doc for doc in documents if doc.category == category]


def limit_results(documents: List[Document], limit: int) -> List[Document]:
    if not isinstance(limit, int) or limit <= 0:
        raise ValueError(f"Limit must be a positive integer, got: {limit}")
    
    return documents[:limit]


def sort_by_date(documents: List[Document], descending: bool = True) -> List[Document]:
    dated_docs = [doc for doc in documents if doc.parsed_date]
    undated_docs = [doc for doc in documents if not doc.parsed_date]
    
    sorted_dated = sorted(dated_docs, key=lambda x: x.parsed_date, reverse=descending)
    
    return sorted_dated + undated_docs
