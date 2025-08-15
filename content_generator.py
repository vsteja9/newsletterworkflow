# content_generator.py
import google.generativeai as genai
import json
import re

def fetch_newsletter_content(api_key, date_range, topic_prompt):
    # --- THIS IS OUR DEBUGGING TEST ---
    print("\n\n>>> DEBUG: Running the CORRECT and NEW content_generator.py file. <<<\n\n")
    # --- IF YOU DON'T SEE THIS MESSAGE, THE WRONG FILE IS BEING RUN ---

    genai.configure(api_key=api_key)
    
    # Using the latest, stable model name
    model_name = 'gemini-1.5-flash-latest'
    print(f">>> DEBUG: Attempting to use model: {model_name} <<<\n")
    model = genai.GenerativeModel(model_name)

    prompt = f"""
    Act as a senior tech journalist for a "Tech Bytes" newsletter. Your task is to create a deep-dive article 
    on the following topic: "{topic_prompt}". The content should be relevant for the date range: {date_range}.
    Your output MUST be a single, valid JSON object. Do not include any text outside of the JSON.
    The JSON object must have the following structure:
    1. "main_title": A compelling main title for the article.
    3. "introduction": A strong introductory paragraph (3-4 lines).
    4. "sections": A list of 4-5 dictionary objects, where each object represents a sub-section of the article.
       - Each section object must have a "title" and "content".
       - For the last section, titled "Future Potential..." or "The Big Picture...", the "content" should be a list of 4-6 strings to be formatted as bullet points.
       - For all other sections, the "content" should be a single string paragraph (3-4 lines long).
    """

    response = model.generate_content(prompt)
    json_text = response.text.replace('```json', '').replace('```', '').strip()
    return json.loads(json_text)