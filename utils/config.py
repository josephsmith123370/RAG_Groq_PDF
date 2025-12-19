"""Carga configuración desde .env"""
from dataclasses import dataclass
from dotenv import load_dotenv
import os

load_dotenv()


@dataclass
class Settings:
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    GROQ_API_URL: str = os.getenv("GROQ_API_URL", "https://api.groq.com")
    GROQ_MODEL: str = os.getenv("GROQ_MODEL", "groq-1")


settings = Settings()
