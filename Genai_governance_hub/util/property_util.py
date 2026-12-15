import configparser
from pathlib import Path


class PropertyUtil:
    @staticmethod
    def get_sql_connection_string(config_path: str = "config.ini") -> str:
        config = configparser.ConfigParser()
        if not Path(config_path).exists():
            raise FileNotFoundError(f"Config file not found: {config_path}")
        config.read(config_path)

        driver = config.get("database", "driver", fallback="ODBC Driver 18 for SQL Server")
        server = config.get("database", "server")
        database = config.get("database", "database")
        trusted = config.get("database", "trusted_connection", fallback="yes")
        trust_cert = config.get("database", "trust_server_certificate", fallback="yes")

        if trusted.strip().lower() in ("yes", "true", "1"):
            auth_part = "Trusted_Connection=yes;"
        else:
            username = config.get("database", "username")
            password = config.get("database", "password")
            auth_part = f"UID={username};PWD={password};"

        return (
            f"DRIVER={{{driver}}};"
            f"SERVER={server};"
            f"DATABASE={database};"
            f"{auth_part}"
            f"TrustServerCertificate={trust_cert};"
        )

    @staticmethod
    def get_mongo_settings(config_path: str = "config.ini") -> tuple[str, str]:
        config = configparser.ConfigParser()
        if not Path(config_path).exists():
            raise FileNotFoundError(f"Config file not found: {config_path}")
        config.read(config_path)

        uri = config.get("mongodb", "uri")
        database = config.get("mongodb", "database")
        return uri, database
