from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings


class Settings(BaseSettings):


    db_host: str = "localhost"
    db_port: int = 5432
    db_name: str = "nexus"
    db_user: str = "nexus_user"
    db_password: SecretStr = SecretStr("")

    jwt_secret: SecretStr = Field(min_length=32)
    access_token_minutes: int = 15
    refresh_token_days: int = 7
    cookie_secure: bool = False 



    diagnostic_initial_questions: int = Field(3, ge=1)
    diagnostic_max_questions: int = Field(5, ge=1)
    diagnostic_demonstrated_accuracy: float = Field(0.8, gt=0, le=1)  
    diagnostic_attention_accuracy: float = Field(0.4, ge=0, lt=1)  
    diagnostic_misconception_trigger: int = Field(2, ge=1) 
    diagnostic_followup_trigger: int = Field(1, ge=1)  


settings = Settings()
