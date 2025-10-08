from typing import List
from src.assemble import Document


def format_document(document: Document) -> str:
    separator = "=" * 80
    lines = [
        separator,
        f"Title: {document.title}",
        f"Date: {document.date or 'Unknown'}",
        f"Category: {document.category or 'Unknown'}",
        f"URL: {document.url}",
        separator,
        document.content,
        ""
    ]
    return "\n".join(lines)


def display_documents(documents: List[Document]) -> None:
    if not documents:
        print("No documents found matching the criteria.")
        return
    
    print(f"\nFound {len(documents)} document(s):\n")
    
    for doc in documents:
        print(format_document(doc))
        print()
