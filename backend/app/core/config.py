import os

DB_URL = os.getenv("DB_URL", "sqlite:///./live_commerce.db")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin1234")
# MediaMTX 훅(ready/notready)을 보낼 수 있는 호스트
MEDIA_HOOK_HOSTS = set(os.getenv("MEDIA_HOOK_HOSTS", "127.0.0.1").split(","))
