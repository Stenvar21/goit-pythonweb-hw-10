from pydantic import ConfigDict, EmailStr
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    db_url: str

    jwt_secret: str
    jwt_algoritm: str = "HS256"
    jwt_expiration_second: int = 3600

    cld_name: str
    cld_api_key: str
    cld_api_secret: str

    mail_username: str
    mail_password: str
    mail_from: EmailStr
    mail_port: int
    mail_server: str
    mail_from_name: str = "Contact Service"
    mail_starttls: bool = False
    mail_ssl_tls: bool = True
    use_credentials: bool = True
    veladate_certs: bool = True

    model_config = ConfigDict(
        extra="ignore", env_file=".env", env_file_encoding="utf-8", case_sensitive=False
    )


settings = Settings()
