from openai import OpenAI
from config import Config

client = OpenAI(api_key=Config.OPENAI_API_KEY)

def generate_post(keywords, platform, post_type, tone):
    prompt = f"""
Platform: {platform}
Post type: {post_type}
Tone: {tone}
Keywords: {keywords}
Generate a title, description, and hashtags.
"""
    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content
