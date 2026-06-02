import urllib.request
import urllib.parse
import json

def search_wikipedia(query: str, language: str = "vi") -> dict:
    """Fetch Wikipedia page summary."""
    try:
        encoded_query = urllib.parse.quote(query.replace(' ', '_'))
        url = f"https://{language}.wikipedia.org/api/rest_v1/page/summary/{encoded_query}"
        
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode())
            return {
                "title": data.get("title"),
                "extract": data.get("extract"),
                "url": data.get("content_urls", {}).get("desktop", {}).get("page")
            }
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return {"error": f"No Wikipedia page found for '{query}' in language '{language}'. Please try another keyword or language."}
        return {"error": str(e)}
    except Exception as e:
        return {"error": str(e)}
