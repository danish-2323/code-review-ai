import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    def __init__(self):
        self.GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
        self.GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
        self.GITHUB_TOKEN: str = os.getenv("GITHUB_TOKEN", "")
        self.GITHUB_WEBHOOK_SECRET: str = os.getenv("GITHUB_WEBHOOK_SECRET", "")
        self.DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./reviews.db")
        self.FRONTEND_URL: str = os.getenv("FRONTEND_URL", "http://localhost:5173")
        self.PORT: int = int(os.getenv("PORT", "8000"))
        self.PRIMARY_AI: str = os.getenv("PRIMARY_AI", "gemini")
        self.FALLBACK_AI: str = os.getenv("FALLBACK_AI", "groq")

        self._validate()

    def _validate(self):
        required = {
            "GEMINI_API_KEY": self.GEMINI_API_KEY,
            "GROQ_API_KEY": self.GROQ_API_KEY,
            "GITHUB_TOKEN": self.GITHUB_TOKEN,
            "GITHUB_WEBHOOK_SECRET": self.GITHUB_WEBHOOK_SECRET,
        }
        missing = [key for key, val in required.items() if not val]
        if missing:
            raise ValueError(
                f"Missing required environment variables: {', '.join(missing)}. "
                "Please copy .env.example to .env and fill in all values."
            )


settings = Settings()
