from openai import OpenAI
from tavily import TavilyClient

from app.core.settings import settings

oai_client = OpenAI(
    api_key=settings.openai_api_key,
    base_url=settings.openai_base_url
)
tavily_client = TavilyClient(api_key=settings.tavily_api_key)
