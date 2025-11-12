
import requests
from pydantic import BaseModel
from typing import List, Optional, Union

class SearchResult(BaseModel):
    title: str
    snippet: str

class SearchResponse(BaseModel):
    success: bool
    error: Optional[str] = None
    results: Optional[List[SearchResult]] = None

def search_wikipedia(query: str) -> SearchResponse:
    """
    Perform a Wikipedia search using the public API.

    This function sends an HTTP GET request to the Wikipedia API's search endpoint
    to find pages related to the given query. It returns a structured response that
    includes search results or error information if the request fails.

    The function handles common request and parsing errors internally, so it never
    raises exceptions. Instead, it returns a SearchResponse object with `success=False`
    and a descriptive error message.

    Args:
        query (str): The search term to query Wikipedia for. Spaces will be replaced
            with '+' to form a valid URL query.

    Returns:
        SearchResponse: A structured result containing:
            - `success` (bool): Whether the request was successful.
            - `error` (Optional[str]): A message describing what went wrong, if any.
            - `results` (Optional[List[SearchResult]]): A list of search result objects,
              each containing a title and snippet if successful.

    Example:
        >>> res = search_wikipedia("capybara")
        >>> if res.success:
        ...     for item in res.results:
        ...         print(item.title)
        ... else:
        ...     print("Error:", res.error)

    Notes:
        - The function includes a custom User-Agent header to comply with
          Wikipedia’s API usage policy.
        - The function has a 10-second timeout to prevent hanging requests.
    """
    url = "https://en.wikipedia.org/w/api.php"
    params = {
        "action": "query",
        "format": "json",
        "list": "search",
        "srsearch": query.replace(" ", "+")
    }
    headers = {
        "User-Agent": "MyWikipediaSearchAgent"
    }

    try:
        response = requests.get(url, params=params, headers=headers, timeout=10)
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        return SearchResponse(success=False, error=f"Request failed: {e}")

    data = response.json()
    items = data.get("query", {}).get("search", []) 

    search_results = [
        SearchResult(title=item["title"], snippet=item["snippet"])
        for item in items
    ]

    return SearchResponse(success=True, results=search_results)

class PageContent(BaseModel):
    title: str
    content: str

class PageResponse(BaseModel):
    success: bool
    error: Optional[str] = None
    page: Optional[PageContent] = None


def get_wikipedia_page(title: str) -> PageResponse:
    """
    Fetch the raw wikitext content of a Wikipedia page.

    This function sends a GET request to Wikipedia’s `action=raw` endpoint to
    retrieve the unformatted wikitext of a specific article. It returns a structured
    response that includes either the page content or an error message if something fails.

    The function handles all network and decoding errors internally, so it will never
    raise exceptions to the caller. Instead, it returns a PageResponse object indicating
    success or failure.

    Args:
        title (str): The exact title of the Wikipedia page to fetch. 
            (Use the title returned from a search result.)

    Returns:
        PageResponse: A structured result containing:
            - `success` (bool): Whether the page was successfully retrieved.
            - `error` (Optional[str]): A message describing what went wrong, if any.
            - `page` (Optional[PageContent]): The page content (title and raw wikitext)
              if the request succeeded.

    Example:
        >>> res = get_wikipedia_page("Capybara")
        >>> if res.success:
        ...     print(res.page.content[:500])
        ... else:
        ...     print("Error:", res.error)

    Notes:
        - The function includes a custom User-Agent header to comply with
          Wikipedia’s API usage policy.
        - The function has a 10-second timeout to prevent hanging requests.
    """

    url = "https://en.wikipedia.org/w/index.php"
    params = {"title": title, "action": "raw"}
    headers = {
        "User-Agent": "MyWikipediaSearchAgent"
    }

    try:
        response = requests.get(url, params=params, headers=headers, timeout=10)
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        return PageResponse(success=False, error=f"Request failed: {e}")

    # Wikipedia raw content is plain text, not JSON
    result_text = response.text.strip()

    if not result_text:
        return PageResponse(success=False, error="Page content is empty or missing.")

    return PageResponse(success=True, page=PageContent(title=title, content=result_text))

