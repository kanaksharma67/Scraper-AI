# 🚀 Company Scraper with AI Enrichment

Welcome to the **Company Scraper with AI Enrichment** project! This tool is designed to automatically gather information from company websites and then use Artificial Intelligence (AI) to summarize and categorize that information. Think of it as a smart assistant that helps you quickly understand what a company does, its contact details, and its online presence.

This project serves as a **prototype** to showcase how AI can be integrated into software engineering tasks, specifically for data extraction and intelligent processing.

## 🎯 What This Project Aims to Do (Objective)

Our main goals for this system are to:
- **Scrape Websites**: Automatically visit and collect data from various websites, such as company profiles, business directories, or e-commerce listings.
- **Extract Key Information**: Pull out important details like the company's name, email address, phone number, a description of what they do, and links to their social media profiles.
- **Clean and Organize Data**: Make sure the extracted information is consistent and easy to use. This includes standardizing phone numbers and cleaning up emails and website links.
- **(Optional) Enhance with AI**: Use Google's Gemini AI to create short summaries and assign categories to each company.
- **Save Results**: Store all the collected and processed information into a structured CSV file, which can then be used for further analysis or other applications.

## ✨ Key Features Explained

Let's break down how this project achieves its objectives:

### 1. Web Scraping with Playwright
**Why we use it:** Modern websites are complex. Many of them use JavaScript to load content dynamically, and some even have built-in protections to prevent automated tools from accessing their data. Traditional tools like `requests` (for fetching web pages) and `BeautifulSoup` (for parsing HTML) alone often can't handle these challenges.
**How it works:** We use **Playwright**, a powerful library that acts like a real web browser. It can open web pages, wait for content to load, and even interact with elements on the page, just like a human user would. This allows us to reliably scrape data from even the most dynamic and protected websites. The `get_rendered_html` function in `get-rendered-html-hvT0E.py` handles this process.

### 2. Data Extraction with BeautifulSoup
**Why we use it:** Once Playwright has loaded the full web page content, we need a way to pick out the specific pieces of information we're interested in.
**How it works:** **BeautifulSoup** is a Python library designed for parsing HTML and XML documents. It helps us navigate the structure of a web page and find specific elements (like headings, paragraphs, or meta tags) that contain the company's name, description, contact details, and social links. The `scrape_company` function in `get-rendered-html-hvT0E.py` uses BeautifulSoup to extract:
  - **Name**: It first looks for the main heading (`<h1>`) on the page. If not found, it checks for OpenGraph metadata (often used by social media platforms to display page titles).
  - **Description**: It tries to find the `<meta description>` tag or OpenGraph description. If those are missing, it looks for the longest paragraph on the page, assuming it contains the most relevant descriptive text.
  - **Email**: The `extract_email` function uses regular expressions to find email patterns within the page's text.
  - **Phone**: The `extract_phone` function uses regular expressions and the `phonenumbers` library to find and validate phone numbers.
  - **Social links**: The `extract_social_links` function searches for links (`<a>` tags) that contain common social media domain names (e.g., "linkedin.com", "twitter.com").

### 3. Data Cleaning & Normalization
**Why we do it:** Raw data from websites can be messy. Phone numbers might be in different formats, and emails or URLs might have extra spaces. To make the data useful and consistent, we need to clean and standardize it.
**How it works:**
- **Phone numbers** are standardized to the [E.164 format](https://en.wikipedia.org/wiki/E.164) using the `phonenumbers` library. This ensures all phone numbers follow a universal standard, making them easier to store and use.
- **Emails & URLs** are deduplicated (removing any duplicate entries) and trimmed (removing extra spaces).
This process ensures that the output data is clean, consistent, and ready for use.

### 4. AI Enrichment with Gemini
**Why we use it:** Beyond just extracting raw data, we want to gain deeper insights into each company. This is where AI comes in.
**How it works:** We leverage **Google's Gemini LLM (Large Language Model)** to process the extracted company information. The `enrich_with_gemini` function sends the company's name, description, and other details to the Gemini AI. Gemini then performs two key tasks:
  - **Summarization**: It generates a concise summary of the company, limited to a maximum of two sentences, providing a quick overview.
  - **Categorization**: It classifies the company into one of several predefined categories: `Tech`, `Retail`, `Finance`, `Healthcare`, `Education`, or `Other`. This helps in organizing and understanding different types of businesses.
  - **Fallback**: If Gemini's response isn't perfectly formatted, the system has a fallback mechanism to still provide a basic summary from the description, ensuring that we always get some useful information.

### 5. Reporting
**Why we do it:** The final step is to present the collected and processed data in an easy-to-understand format.
**How it works:** All the results are saved into a CSV (Comma Separated Values) file named **`companies_output.csv`**. This file includes all the extracted and enriched fields for each company. The system also provides basic reporting on:
  - The total number of company profiles scraped.
  - Any missing values (e.g., if an email or phone number couldn't be found).
  - Error statistics, particularly if there were issues with Gemini's AI enrichment (`gemini_error` field).

## 📥 How to Provide Input (Inputs)
The project takes a list of **target URLs** as its input. These URLs are defined directly within the `get-rendered-html-hvT0E.py` file.

### Example Demo Websites Tested:
To demonstrate its capabilities, the project has been tested with these types of demo sites:
- `https://www.scrapethissite.com/pages/simple/`
- `https://www.scrapethissite.com/pages/forms/`
- `https://www.scrapethissite.com/pages/ajax-javascript/`

⚠️ **Important Note on Real-World Websites:**
It's crucial to understand that many real-world websites (like **Clutch**, **YellowPages**, or **GoodFirms**) employ advanced anti-bot protections such as **Cloudflare**, **CAPTCHA**, or sophisticated bot detection systems.
As a result:
- It might not always be possible to retrieve emails and phone numbers from these highly protected sites.
- This is a common and expected challenge in real-world web scraping scenarios, and it's not an error in the code itself.

## 📤 What You Get Out (Output Fields)
Each row in the `companies_output.csv` file will contain the following structured information:

| Field         | Description                                                                 |
|---------------|-----------------------------------------------------------------------------|
| `url`         | The original website URL that was scraped.                                  |
| `name`        | The extracted name of the company or the title of the page.                 |
| `description` | A summary of the company, either from its meta description or a main paragraph on the page. |
| `email`       | The first email address found on the page (if available).                   |
| `phone`       | The first phone number found on the page, standardized to E.164 format.     |
| `social_links`| A dictionary containing links to the company's LinkedIn, Twitter, Facebook, and Instagram profiles (if present). |
| `summary`     | A short, 1-2 sentence summary of the company generated by Gemini AI.        |
| `category`    | The AI-classified type of company (e.g., Tech, Retail, Finance, Healthcare, Education, Other). |
| `gemini_error`| Any error messages encountered if Gemini's AI output could not be properly processed. |

## ⚙️ How to Set Up (Installation)
To get this project running on your local machine, follow these steps:

\`\`\`bash
# 1. Clone the repository from GitHub
git clone <repo-url>
cd <project-folder>

# 2. Create a virtual environment to manage project dependencies
python -m venv .venv
# 3. Activate the virtual environment
source .venv/bin/activate   # On Windows: .venv\Scripts\activate

# 4. Install all required Python libraries
pip install -r requirements.txt

# 5. Make .env file and store Gemini api key their
GEMINI_API_KEY="API_KEY_HERE"

# 5. Install Playwright's browser drivers (Chromium, Firefox, WebKit)
playwright install
\`\`\`

## 🚀 How to Use (Usage)

1.  **Specify Target URLs**: Open the `get-rendered-html-hvT0E.py` file and add the websites you want to scrape to the `URLS` list.
2.  **Run the Script**: Execute the Python script from your terminal:

    \`\`\`bash
    python get-rendered-html-hvT0E.py
    \`\`\`

3.  **View Output**: After the script finishes, the extracted and enriched data will be saved in a file named `companies_output.csv` in your project directory.

### 📊 Example Output
Here's what a sample row in your `companies_output.csv` might look like:

\`\`\`csv
url,name,email,phone,description,social_links,summary,category,gemini_error
https://www.scrapethissite.com/pages/simple/,"Countries of the World: A Simple Example",,,,"","A demo site that lists country data, useful for learning scraping.","Education",""
\`\`\`

## 📦 What's Included (Deliverables)

This project provides:
-   **Python Code (`get-rendered-html-hvT0E.py`)**: The core script that orchestrates the scraping, parsing, and AI enrichment.
    -   It uses **Playwright** for robust web scraping.
    -   **BeautifulSoup** for efficient HTML parsing.
    -   **Gemini LLM** for intelligent data enrichment.
-   **CSV Output**: A structured `companies_output.csv` file containing all the processed company data.
-   **Documentation (`README.md`)**: This file, explaining the project in detail.

## ❗ Important Considerations (Notes)

-   **Bot Protection**: As mentioned earlier, many production websites actively use bot protection. While this prototype effectively demonstrates the scraping and enrichment pipeline on demo sites, a real-world production system would likely require additional techniques such as:
    -   **Proxy rotation**: Using different IP addresses to avoid being blocked.
    -   **Headless browser stealth techniques**: Making the automated browser activity appear more human-like.
    -   **CAPTCHA solving**: Integrating services to solve CAPTCHAs.
-   **Evaluation Focus**: For the purpose of evaluating this prototype, we rely on `scrapethissite.com` demo pages. These sites are designed to be easily scrapable, allowing us to confirm that the entire data pipeline (from scraping to AI enrichment) works correctly end-to-end.
-   **Missing Contact Information**: If the `email` or `phone` fields in the `companies_output.csv` are empty, it's generally not an error in the code. It simply means that the test websites (or the specific pages scraped) did not publicly expose that contact data.
