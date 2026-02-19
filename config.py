from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    OPENAI_API_KEY: str
    OPENAI_MODEL: str = "gpt-4o"
    HF_DAILY_PAPERS_URL: str = "https://huggingface.co/api/daily_papers"
    OUTPUT_DIR: str = "output"
    MAX_CONCURRENT_SUMMARIES: int = 5

    model_config = {"env_file": ".env"}


settings = Settings()
