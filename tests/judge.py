"""The judge LLM for DeepEval metrics (M4). One place to change the judge model"""
import os
from dotenv import load_dotenv
from deepeval.models import GeminiModel

load_dotenv()

JUDGE = GeminiModel(
    model=os.getenv("JUDGE_MODEL", "gemini-3.7-flash"),
    api_key=os.environ["GEMINI_API_KEY"], # reuse the bot's key; no second secret
)
