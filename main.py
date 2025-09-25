import os
import re
import json
import time
from bs4 import BeautifulSoup
import pandas as pd
import phonenumbers
from dotenv import load_dotenv
from playwright.sync_api import sync_playwright
import google.generativeai as genai

# Load environment variables
load_dotenv()

# Configure Gemini API key
API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    raise RuntimeError("Please set GEMINI_API_KEY environment variable before running.")
genai.configure(api_key=API_KEY)


def get_rendered_html(url, timeout=30000, wait_selector=None):
    """Load and return rendered HTML content for a given URL using Playwright."""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        try:
            page.goto(url, timeout=timeout)
            if wait_selector:
                page.wait_for_selector(wait_selector, timeout=timeout)
            else:
                time.sleep(2)
            html = page.content()
        finally:
            browser.close()
    return html


def extract_email(text):
    """Extract the first email address found in the given text."""
    if not text:
        return None
    match = re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-z]{2,}", text)
    return match.group(0) if match else None


def extract_phone(text):
    """Extract and validate the first phone number found in the given text."""
    if not text:
        return None
    matches = re.findall(r'\+?\d[\d\-\s\(\)]{6,}\d', text)
    for raw in matches:
        try:
            parsed = phonenumbers.parse(raw, None)
            if phonenumbers.is_valid_number(parsed):
                return phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)
        except Exception:
            continue
    return None


def extract_social_links(soup):
    """Extract social media profile links if present."""
    links = {"linkedin": None, "twitter": None, "facebook": None, "instagram": None}
    for a in soup.find_all("a", href=True):
        href = a["href"].lower()
        if "linkedin.com" in href and not links["linkedin"]:
            links["linkedin"] = a["href"]
        elif "twitter.com" in href and not links["twitter"]:
            links["twitter"] = a["href"]
        elif "facebook.com" in href and not links["facebook"]:
            links["facebook"] = a["href"]
        elif "instagram.com" in href and not links["instagram"]:
            links["instagram"] = a["href"]
    return links


def first_sentences(text, n=2):
    """Return the first n sentences from a block of text."""
    if not text:
        return None
    parts = re.split(r'(?<=[.!?])\s+', text.strip())
    return " ".join(parts[:n])


def safe_parse_json_from_text(text):
    """Attempt to extract a valid JSON object from a text response."""
    if not text:
        return None
    try:
        return json.loads(text.strip())
    except Exception:
        pass

    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        candidate = text[start:end+1]
        try:
            return json.loads(candidate)
        except Exception:
            try:
                candidate2 = candidate.replace("'", '"')
                return json.loads(candidate2)
            except Exception:
                pass

    summary, category = None, None
    m_summary = re.search(r"summary\s*[:\-]\s*(.+)", text, re.I)
    m_cat = re.search(r"category\s*[:\-]\s*(.+)", text, re.I)
    if m_summary:
        summary = m_summary.group(1).strip().splitlines()[0]
    if m_cat:
        category = m_cat.group(1).strip().splitlines()[0]
    if summary or category:
        return {"summary": summary, "category": category}
    return None


def get_text_from_soup(soup):
    """Extract visible text from a BeautifulSoup object."""
    return soup.get_text(separator=" ", strip=True)


def scrape_company(url):
    """Scrape company information (name, description, email, phone, social links) from a given URL."""
    try:
        html = get_rendered_html(url, wait_selector="h1")
    except Exception:
        html = get_rendered_html(url)

    soup = BeautifulSoup(html, "html.parser")
    text = get_text_from_soup(soup)

    # Company name
    name = None
    h1 = soup.find("h1")
    if h1 and h1.get_text(strip=True):
        name = h1.get_text(strip=True)
    else:
        og_title = soup.find("meta", property="og:title") or soup.find("meta", attrs={"name": "og:title"})
        if og_title and og_title.get("content"):
            name = og_title["content"]

    # Description
    description = None
    meta_desc = soup.find("meta", attrs={"name": "description"}) or soup.find("meta", property="og:description")
    if meta_desc and meta_desc.get("content"):
        description = meta_desc["content"]
    else:
        paragraphs = [p.get_text(" ", strip=True) for p in soup.find_all("p") if p.get_text(strip=True)]
        if paragraphs:
            paragraphs.sort(key=lambda s: len(s), reverse=True)
            description = paragraphs[0]

    # Contact info
    email = extract_email(text)
    phone = extract_phone(text)
    social_links = extract_social_links(soup)

    return {
        "url": url,
        "name": name or None,
        "email": email,
        "phone": phone,
        "description": description or text[:400],
        "social_links": social_links
    }


def enrich_with_gemini(company):
    """Use Gemini to summarize and categorize company information."""
    try:
        model = genai.GenerativeModel("gemini-1.5-flash")
        prompt = f"""
You are given the following company data:
Name: {company.get('name') or 'N/A'}
Description: {company.get('description') or 'N/A'}
Website: {company.get('url')}
Email: {company.get('email') or 'N/A'}
Phone: {company.get('phone') or 'N/A'}
Social Links: {company.get('social_links') or 'N/A'}

Tasks:
1) Produce a short summary (max 2 sentences).
2) Classify the company into a single category from: Tech, Retail, Finance, Healthcare, Education, Other.

Respond ONLY in valid JSON with keys: summary, category.
Example: {{"summary": "Short summary.", "category": "Tech"}}
"""
        response = model.generate_content(prompt)
        response_text = getattr(response, "text", None) or getattr(response, "output_text", None) or str(response)
        parsed = safe_parse_json_from_text(response_text)
        if parsed and ("summary" in parsed or "category" in parsed):
            return {**company, "summary": parsed.get("summary"), "category": parsed.get("category"), "gemini_error": None}
        else:
            return {**company, "summary": first_sentences(company.get("description") or "", 2),
                    "category": "Other", "gemini_error": "JSON parsing failed"}
    except Exception as e:
        return {**company, "summary": first_sentences(company.get("description") or "", 2),
                "category": "Other", "gemini_error": str(e)}


if __name__ == "__main__":
    # Demo-friendly sites (not blocked by bot protections)
    URLS = [
        "https://www.scrapethissite.com/pages/simple/",
        "https://clutch.co/profile/intellectsoft",
        "https://www.scrapethissite.com/pages/forms/",
        "https://www.scrapethissite.com/pages/ajax-javascript/"
    ]

    results = []
    for url in URLS:
        print("\nScraping:", url)
        company = scrape_company(url)
        print("Raw extracted:", {k: (str(v)[:120] + "..." if isinstance(v, str) and len(str(v)) > 120 else v) for k, v in company.items()})
        enriched = enrich_with_gemini(company)
        print("Enriched result:", {k: (str(v)[:120] + "..." if isinstance(v, str) and len(str(v)) > 120 else v) for k, v in enriched.items()})
        results.append(enriched)

    df = pd.DataFrame(results)
    out = "companies_output.csv"
    df.to_csv(out, index=False)
    print(f"\nWrote {out}")
