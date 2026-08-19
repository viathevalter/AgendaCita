import os
from pathlib import Path
from dotenv import load_dotenv

# Carrega .env do diretorio raiz do backend se existir
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

class Settings:
    PROJECT_NAME: str = "Cita Bot SaaS Espana"
    VERSION: str = "2.0.0"
    SECRET_KEY: str = os.getenv("SECRET_KEY", "cita_bot_saas_super_secret_key_2026")
    ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))
    
    # Anti-Captcha e Chaves Públicas
    ANTICAPTCHA_API_KEY: str = os.getenv("ANTICAPTCHA_API_KEY", "")
    PUBLIC_CONNECT_KEY: str = os.getenv("PUBLIC_CONNECT_KEY", "")
    SMS_WEBHOOK_TOKEN: str = os.getenv("SMS_WEBHOOK_TOKEN", "")
    
    # Configurações do Bot de Automação
    BOT_HEADLESS: bool = os.getenv("BOT_HEADLESS", "false").lower() == "true"
    
    # Diretorios e Permissoes Locais
    BASE_DIR: Path = Path(__file__).resolve().parent.parent
    ARTIFACTS_DIR: Path = BASE_DIR / "artifacts"
    LOGS_DIR: Path = BASE_DIR / "logs"

    @classmethod
    def ensure_directories(cls):
        """Garante a criacao e permissoes adequadas para pastas de artefatos e logs"""
        for folder in [cls.ARTIFACTS_DIR, cls.LOGS_DIR]:
            try:
                folder.mkdir(parents=True, exist_ok=True)
            except Exception as e:
                print(f"Aviso de permissao na pasta {folder}: {e}")

settings = Settings()
settings.ensure_directories()
