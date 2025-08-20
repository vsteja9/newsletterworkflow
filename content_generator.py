import google.generativeai as genai
import json
import re

def fetch_newsletter_content(api_key, start_date, end_date, optional_topics=None):
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-1.5-flash-latest')

    if optional_topics:
        topic_instruction = f"""
        Your task is to write a detailed summary for each of the following 3 topics: {', '.join(optional_topics)}.
        The LAST topic ('{optional_topics[2]}') MUST be a longer, more detailed feature summary of 235 words to fill the page.
        The first two topics should be 188 words each.
        """
    else:
        topic_instruction = f"""
        Your task is to analyze news between {start_date} and {end_date} to identify the top 3 most impactful news events
        relevant to software engineers. The third and final topic in the list MUST be a longer,
        more detailed feature summary of 235 words to ensure the layout is balanced. The other two topics must be 188 words.
        """

    prompt = f"""
    Act as a Senior Technology Editor and a rigorous Fact-Checker.
    {topic_instruction}

    You must also generate two fun, tech-related riddles.

     Your research MUST be from globally trusted, primary tech news sources (e.g., TechCrunch, The Verge, Reuters).
    You MUST NOT hallucinate facts or invent information.

    **Core Directives:** Factual integrity is mandatory. Summaries must be accurate and based on trusted tech news sources.

    **Mandatory Output Specification:**
    Return your response as a single, valid JSON object with two root keys: "topics" and "fun_zone".
    - "topics": An array of exactly 3 topic objects, each with a "title", "content", and optional "author".
    - "fun_zone": An object with a "riddles" key, which is an array of 2 riddle strings.
    """
    
    try:
        response = model.generate_content(prompt)
        # Use a regular expression to find the JSON block, ignoring any surrounding text
        match = re.search(r'\{.*\}', response.text, re.DOTALL)
        
        if match:
            json_text = match.group(0)
            return json.loads(json_text)
        else:
            print("ERROR: Could not find a valid JSON object in the AI response.")
            print("Raw response from API:", response.text)
            raise ValueError("No valid JSON found in response.")
            
    except Exception as e:
        print(f"An error occurred during content generation or JSON parsing: {e}")
        raise