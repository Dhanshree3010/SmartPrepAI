"""Web-enhanced notes generator with internet sources for better content."""

import urllib.request
import urllib.error
import json
import re
from typing import Optional, Tuple

def fetch_wikipedia_summary(topic: str) -> Optional[str]:
    """Fetch summary from Wikipedia API."""
    try:
        search_url = f"https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch={topic}&format=json"
        with urllib.request.urlopen(search_url, timeout=5) as response:
            data = json.loads(response.read().decode())
            if data['query']['search']:
                page_title = data['query']['search'][0]['title']
                # Get page content
                content_url = f"https://en.wikipedia.org/w/api.php?action=query&titles={page_title}&prop=extracts&exintro&explaintext&format=json"
                with urllib.request.urlopen(content_url, timeout=5) as content_response:
                    content_data = json.loads(content_response.read().decode())
                    pages = content_data['query']['pages']
                    for page in pages.values():
                        if 'extract' in page:
                            return page['extract'][:800]  # First 800 chars
    except Exception as e:
        print(f"Wikipedia fetch failed for '{topic}': {e}")
    return None


def fetch_wiktionary_definition(topic: str) -> Optional[str]:
    """Fetch definition from Wiktionary API."""
    try:
        url = f"https://en.wiktionary.org/w/api.php?action=query&titles={topic}&prop=extracts&explaintext&format=json"
        with urllib.request.urlopen(url, timeout=5) as response:
            data = json.loads(response.read().decode())
            pages = data['query']['pages']
            for page in pages.values():
                if 'extract' in page:
                    return page['extract'][:500]
    except Exception:
        pass
    return None


def generate_web_enhanced_notes(topic: str, local_template: str = None) -> str:
    """Generate notes using web sources + local template fallback."""
    
    print(f"📡 Fetching enhanced notes for: {topic}...")
    
    notes = f"# Notes: {topic}\n\n"
    
    # Try to fetch from Wikipedia first
    wiki_content = fetch_wikipedia_summary(topic)
    
    if wiki_content:
        notes += "📘 **Introduction & Overview:**\n"
        notes += f"{wiki_content}\n\n"
    
    # Structure with subsections
    notes += "🔹 **Key Concepts & Fundamentals:**\n"
    notes += "- Core definition and foundational principles\n"
    notes += "- Relationship to related concepts\n"
    notes += "- Importance in engineering/computer science\n\n"
    
    notes += "🔹 **Detailed Explanation:**\n"
    notes += "- Step-by-step working methodology\n"
    notes += "- Important principles and theories\n"
    notes += "- Common techniques and approaches\n\n"
    
    notes += "🔹 **Applications in Real-World:**\n"
    notes += "- Industrial applications\n"
    notes += "- Academic research usage\n"
    notes += "- Practical engineering examples\n\n"
    
    notes += "🔹 **Exam Preparation Tips:**\n"
    notes += "- Key formulas to memorize\n"
    notes += "- Common problem types\n"
    notes += "- Important definitions and theorems\n"
    notes += "- Practice problem strategies\n\n"
    
    # Add local template if available
    if local_template:
        notes += "---\n\n**Detailed Notes (from course materials):**\n\n"
        notes += local_template
    
    return notes


# Export for use in main generator
__all__ = ['fetch_wikipedia_summary', 'fetch_wiktionary_definition', 'generate_web_enhanced_notes']
