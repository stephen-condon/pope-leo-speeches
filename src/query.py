import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Optional, Tuple
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed


BASE_URL = "https://www.vatican.va/content/leo-xiv/en"

VALID_CATEGORIES = [
    "speeches",
    "letters",
    "homilies",
    "audiences",
    "messages",
    "apostolic_letters",
    "motu_proprio"
]


def fetch_category_index(category: str, year: Optional[int] = None, month: Optional[str] = None) -> str:
    if category not in VALID_CATEGORIES:
        raise ValueError(f"Invalid category: {category}. Must be one of {VALID_CATEGORIES}")
    
    url_category = "apost_letters" if category == "apostolic_letters" else category
    
    if year and month:
        url = f"{BASE_URL}/{url_category}/{year}/{month}.index.html"
    elif year:
        url = f"{BASE_URL}/{url_category}/{year}.index.html"
    else:
        url = f"{BASE_URL}/{url_category}.index.html"
    
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    return response.text


def fetch_document_content(url: str) -> str:
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    return response.text


def parse_document_metadata(html: str, url: str) -> Dict[str, str]:
    soup = BeautifulSoup(html, 'html.parser')
    
    title_tag = soup.find('title')
    title = title_tag.get_text(strip=True) if title_tag else "Untitled"
    
    breadcrumbs = soup.find_all('a', href=True)
    category = None
    for crumb in breadcrumbs:
        href = crumb.get('href', '')
        for cat in VALID_CATEGORIES:
            if f"/{cat}/" in href or f"/{cat}.index" in href:
                category = cat
                break
    
    date_str = None
    date_patterns = soup.find_all(string=lambda text: text and any(month in text for month in 
        ['January', 'February', 'March', 'April', 'May', 'June', 
         'July', 'August', 'September', 'October', 'November', 'December']))
    
    for pattern in date_patterns:
        try:
            date_str = pattern.strip()
            break
        except:
            continue
    
    soup_copy = BeautifulSoup(str(soup), 'html.parser')
    
    for script in soup_copy.find_all(['script', 'style', 'nav', 'header']):
        script.decompose()
    
    for elem in soup_copy.find_all(attrs={'class': True}):
        classes = elem.get('class', [])
        if any(c in ['menu', 'navigation', 'breadcrumb', 'nav', 'header-section'] for c in classes):
            elem.decompose()
    
    all_paragraphs = soup_copy.find_all('p')
    content_paragraphs = []
    
    for p in all_paragraphs:
        text = p.get_text(strip=True)
        if len(text) > 100 and not any(skip in text.lower() for skip in ['copyright', 'all rights reserved', 'contact us']):
            content_paragraphs.append(text)
    
    content = "\n\n".join(content_paragraphs) if content_paragraphs else ""
    
    return {
        'title': title,
        'date': date_str,
        'category': category,
        'content': content,
        'url': url
    }


def extract_document_links(html: str, base_url: str = BASE_URL) -> Tuple[List[str], bool]:
    soup = BeautifulSoup(html, 'html.parser')
    links = []
    
    for link in soup.find_all('a', href=True):
        href = link.get('href')
        if '/documents/' in href and '.html' in href:
            if href.startswith('http'):
                full_url = href
            elif href.startswith('/'):
                full_url = f"https://www.vatican.va{href}"
            else:
                full_url = f"{base_url}/{href}"
            
            links.append(full_url)
    
    english_links = [link for link in links if '/en/' in link]
    has_non_english = len(links) > 0 and len(english_links) == 0
    
    return (list(set(english_links)), has_non_english)


def fetch_document_with_error_handling(link: str) -> Optional[Dict[str, str]]:
    try:
        doc_html = fetch_document_content(link)
        doc_metadata = parse_document_metadata(doc_html, link)
        return doc_metadata
    except Exception as e:
        return None


def fetch_category_documents(category: str, year: int, max_docs: int = 2) -> Tuple[List[Dict[str, str]], bool]:
    documents = []
    all_links = []
    has_non_english_only = False
    
    try:
        index_html = fetch_category_index(category, year=year)
        links, non_eng = extract_document_links(index_html)
        all_links.extend(links)
        has_non_english_only = has_non_english_only or non_eng
    except Exception as e:
        pass
    
    try:
        no_year_html = fetch_category_index(category)
        links, non_eng = extract_document_links(no_year_html)
        all_links.extend(links)
        has_non_english_only = has_non_english_only or non_eng
    except Exception as e:
        pass
    
    months = ['january', 'february', 'march', 'april', 'may', 'june', 
              'july', 'august', 'september', 'october', 'november', 'december']
    
    for month in months:
        if len(all_links) >= max_docs * 3:
            break
        try:
            month_html = fetch_category_index(category, year=year, month=month)
            links, non_eng = extract_document_links(month_html)
            all_links.extend(links)
            has_non_english_only = has_non_english_only or non_eng
        except Exception as e:
            continue
    
    document_links = list(set(all_links))[:max_docs]
    
    if document_links:
        with ThreadPoolExecutor(max_workers=5) as executor:
            future_to_link = {executor.submit(fetch_document_with_error_handling, link): link 
                            for link in document_links}
            
            for future in as_completed(future_to_link):
                result = future.result()
                if result:
                    documents.append(result)
    
    return (documents, has_non_english_only and len(documents) == 0)


def fetch_all_documents(category: Optional[str] = None, target_date: Optional[str] = None) -> Tuple[List[Dict[str, str]], bool]:
    documents = []
    year = datetime.now().year
    has_non_english_only = False
    
    categories = [category] if category else VALID_CATEGORIES
    
    with ThreadPoolExecutor(max_workers=3) as executor:
        future_to_category = {executor.submit(fetch_category_documents, cat, year, 2): cat 
                             for cat in categories}
        
        for future in as_completed(future_to_category):
            result, non_eng = future.result()
            documents.extend(result)
            has_non_english_only = has_non_english_only or non_eng
    
    return (documents, has_non_english_only and len(documents) == 0)
