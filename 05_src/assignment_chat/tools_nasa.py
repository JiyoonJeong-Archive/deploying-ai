# tools_nasa.py
import requests
from langchain.tools import tool

# added to load environment variables from .env file while hiding the NASA API key-m 
import os
from dotenv import load_dotenv
load_dotenv()
load_dotenv(".secrets_new")
nasa_api = os.getenv('NASA_API_KEY')

@tool
def get_nasa_space_data() -> str:
    """
    Fetches contemporary astronomical information from the NASA Astronomy Picture of the Day (APOD) API.
    Returns structured data that needs to be translated into an academic, natural tone.
    """
    url = f"https://api.nasa.gov/planetary/apod?api_key={nasa_api}"
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            return f"Date: {data.get('date')} | Title: {data.get('title')} | Explanation: {data.get('explanation')}"
        return f"NASA API returned code: {response.status_code}"
    except Exception as e:
        return f"Failed to reach NASA API: {str(e)}"