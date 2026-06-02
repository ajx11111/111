import os

DATABASE_PATH = os.path.join(os.path.dirname(__file__), "data", "store.db")
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
# Set your Taobao/Tmall store URL here
STORE_URL = os.environ.get("STORE_URL", "")
