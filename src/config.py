"""Pipeline configuration."""
import os

# LLM settings
LLM_MODEL = os.environ.get("LLM_MODEL", "gpt-4o-mini")
LLM_TEMPERATURE = float(os.environ.get("LLM_TEMPERATURE", "0.3"))
MAX_WORKERS = int(os.environ.get("MAX_WORKERS", "10"))
MAX_RETRIES = int(os.environ.get("MAX_RETRIES", "3"))

# Output
OUTPUT_DIR = os.environ.get("OUTPUT_DIR", "output")
