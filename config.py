import os
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("TOKEN")
MASTER_ID = os.getenv("MASTER_ID")

DEFAULT_LANG = "ru"
