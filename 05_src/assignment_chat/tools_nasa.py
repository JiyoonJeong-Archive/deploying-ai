# tools_nasa.py
import requests
from langchain.tools import tool

@tool
def get_nasa_space_data() -> str:
    """
    Fetches contemporary astronomical information from the NASA Astronomy Picture of the Day (APOD) API.
    Returns structured data that needs to be translated into an academic, natural tone.
    """
    url = "https://api.nasa.gov/planetary/apod?api_key=m84PpG9SB8KFHmWeZ47xfuj3sOv01bnhSFFPQjWA"
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            return f"Date: {data.get('date')} | Title: {data.get('title')} | Explanation: {data.get('explanation')}"
        return f"NASA API returned code: {response.status_code}"
    except Exception as e:
        return f"Failed to reach NASA API: {str(e)}"