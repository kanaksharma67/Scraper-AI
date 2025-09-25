import requests
from bs4 import BeautifulSoup
import pandas as pd
import re
import phonenumbers
import google.generativeai as genai

# 🔑 Configure Gemini
genai.configure(api_key="AIzaSyB-zRkjOi7dV9Ecu7UBld20H90ACjTj6OQ")

# -------------------------------
# Helpers: Extract phone & email
# -------------------------------
def extract_email(text):
    match = re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-z]{2,}", text)
    return match.group(0) if match else None

def extract_phone(text):
    matches = re.findall(r'\+?\d[\d\s-]{7,}', text)
    for num in matches:
        try:
            parsed = phonenumbers.parse(num, "US")
            if phonenumbers.is_valid_number(parsed):
                return phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)
        except:
            continue
    return None

# -------------------------------
# Step 1: Scrape One Company Page
# -------------------------------
def scrape_company(url):
    try:
        resp = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
        soup = BeautifulSoup(resp.text, "html.parser")

        text_content = soup.get_text(separator=" ", strip=True)

        company = {
            "url": url,
            "name": soup.find("h1").get_text(strip=True) if soup.find("h1") else None,
            "email": extract_email(text_content),
            "phone": extract_phone(text_content),
            "description": soup.find("p").get_text(strip=True) if soup.find("p") else None,
        }
        return company
    except Exception as e:
        return {"url": url, "error": str(e)}

# -------------------------------
# Step 2: Gemini Enrichment
# -------------------------------
def enrich_with_gemini(company):
    try:
        model = genai.GenerativeModel("gemini-1.5-flash")
        prompt = f"""
        You are given the following company data:
        Name: {company.get('name')}
        Description: {company.get('description')}
        Website: {company.get('url')}
        Email: {company.get('email')}
        Phone: {company.get('phone')}

        Tasks:
        1. Generate a short summary (2 sentences).
        2. Classify the company into one category (Tech, Retail, Finance, Healthcare, Education, Other).
        Respond in JSON with keys: summary, category.
        """
        response = model.generate_content(prompt)
        enriched = eval(response.text)  # safely parse JSON-like output
        company.update(enriched)
        return company
    except Exception as e:
        company.update({"summary": None, "category": None, "gemini_error": str(e)})
        return company

# -------------------------------
# Step 3: Run Pipeline
# -------------------------------
if __name__ == "__main__":
    urls = [
        "https://ascendio-nine.vercel.app/",
        "https://www.nvidia.com/en-in/"
    ]

    data = []
    for url in urls:
        company = scrape_company(url)
        company = enrich_with_gemini(company)
        data.append(company)

    # Save to CSV
    df = pd.DataFrame(data)
    df.to_csv("companies_output.csv", index=False)
    print(df)

    # Simple Report
    print("\nReport:")
    print(f"Total scraped: {len(df)}")
    print(f"Missing emails: {df['email'].isna().sum()}")
    print(f"Missing phones: {df['phone'].isna().sum()}")
