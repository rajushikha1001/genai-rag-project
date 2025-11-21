# config.py - environment-config helpers. Use env vars in prod (do not hardcode secrets)

from pydantic import BaseSettings

class Settings(BaseSettings):
    APP_HOST: str = "0.0.0.0"        # host the uvicorn app will bind to
    APP_PORT: int = 8000            # port uvicorn uses
    MODEL_DIR: str = "/data/model"  # where index & embeddings are stored in container
    TOP_K: int = 5                  # how many docs to retrieve
    # Add cloud-related URLs/keys as env vars in Jenkins/Azure Key Vault
    DATABRICKS_HOST: str = ""       # optional - Databricks API host
    DATABRICKS_TOKEN: str = ""      # optional - Databricks API token

    class Config:
        env_file = ".env"           # load from .env in dev

settings = Settings()
