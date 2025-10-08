import argparse
import sys
from datetime import datetime
from src.query import fetch_all_documents
from src.assemble import (
    build_documents,
    filter_by_date,
    filter_by_category,
    limit_results,
    sort_by_date,
    CategoryEnum
)
from src.display import display_documents


def validate_date(date_str: str) -> str:
    try:
        datetime.strptime(date_str, "%m-%d-%Y")
        return date_str
    except ValueError:
        raise argparse.ArgumentTypeError(f"Invalid date format: {date_str}. Expected MM-DD-YYYY")


def validate_limit(limit_str: str) -> int:
    try:
        limit = int(limit_str)
        if limit <= 0:
            raise ValueError()
        return limit
    except ValueError:
        raise argparse.ArgumentTypeError(f"Limit must be a positive integer, got: {limit_str}")


def validate_category(category_str: str) -> str:
    valid_categories = [c.value for c in CategoryEnum]
    if category_str not in valid_categories:
        raise argparse.ArgumentTypeError(
            f"Invalid category: {category_str}. Must be one of {valid_categories}"
        )
    return category_str


def main():
    parser = argparse.ArgumentParser(
        description="Fetch and display Pope Leo XIV's writings and speeches from vatican.va"
    )
    
    parser.add_argument(
        "--date",
        type=validate_date,
        help="Filter by date in MM-DD-YYYY format"
    )
    
    parser.add_argument(
        "--limit",
        type=validate_limit,
        default=5,
        help="Maximum number of results to return (default: 5)"
    )
    
    parser.add_argument(
        "--category",
        type=validate_category,
        choices=[c.value for c in CategoryEnum],
        help=f"Filter by category: {', '.join([c.value for c in CategoryEnum])}"
    )
    
    args = parser.parse_args()
    
    try:
        print("Fetching documents from vatican.va...")
        raw_documents, no_english = fetch_all_documents(category=args.category, target_date=args.date)
        
        if no_english:
            print("No English translations available for the requested documents.")
            sys.exit(0)
        
        documents = build_documents(raw_documents)
        
        documents = sort_by_date(documents, descending=True)
        
        if args.date:
            documents = filter_by_date(documents, args.date)
        
        if args.category:
            documents = filter_by_category(documents, args.category)
        
        documents = limit_results(documents, args.limit)
        
        display_documents(documents)
        
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
