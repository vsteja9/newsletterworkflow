import google.generativeai as genai
import json

def fetch_newsletter_content(api_key, start_date, end_date):
    """
    Finds trending tech topics and generates full, concise content for each.
    """
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-1.5-flash-latest')

    prompt = f"""
    Act as a Senior Technology Editor and a rigorous Fact-Checker for a professional newsletter. Your primary directive is to ensure absolute factual accuracy and relevance for an audience of software engineers and other technology professionals.

    Your task is to analyze and synthesize information from globally trusted, primary tech news sources (e.g., TechCrunch, The Verge, Ars Technica, Bloomberg Technology, Reuters, official engineering blogs from major tech companies) to identify the top 4 most impactful advancements and news events between {start_date} and {end_date}.

    **Core Directives (Non-Negotiable):**

    1.  **Audience Relevance:** The chosen topics MUST be directly useful or highly relevant to software engineers and tech employees. Prioritize news about new software frameworks, major updates to cloud services, significant open-source releases, impactful cybersecurity vulnerabilities, or major shifts in software development methodologies.
    2.  **Factual Integrity:** You MUST NOT hallucinate, invent, or twist information. Your summary must be a direct and accurate representation of the facts reported in the source articles. Do not add speculative commentary or personal opinions.
    3.  **Source Vetting:** The information must be verifiable against the trusted sources mentioned above.

    **Mandatory Output Specification:**

    For each of the 4 topics you identify, you must provide:
    1.  A short, compelling, and fact-based "title".
    2.  A detailed "content" summary. This summary MUST be a single paragraph and strictly between 150 and 200 words. This word count is a mandatory constraint.
    3.  An "author" name if one is clearly and prominently credited in the source article, otherwise the author field must be null.

    Return your response as a single, valid JSON object with a root key "topics", which is an array of 4 topic objects.
    """
    
    try:
        response = model.generate_content(prompt)
        json_text = response.text.replace('```json', '').replace('```', '').strip()
        return json.loads(json_text)
    except Exception as e:
        print("An error occurred during content generation or JSON parsing.")
        print(f"Error details: {e}")
        print("Raw response from API:", response.text)
        raise
