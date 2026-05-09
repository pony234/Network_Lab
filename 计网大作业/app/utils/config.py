import configparser
from pathlib import Path


DEFAULT_CONFIG = {
    "mysql": {
        "host": "127.0.0.1",
        "port": "3306",
        "user": "root",
        "password": "123456",
        "database": "socket_mail_client",
    }
}


def load_config(path: str = "config.ini") -> configparser.ConfigParser:
    cfg = configparser.ConfigParser()
    cfg.read_dict(DEFAULT_CONFIG)
    cfg_path = Path(path)
    if cfg_path.exists():
        # Use utf-8-sig so files with BOM (common on Windows) are parsed correctly.
        cfg.read(path, encoding="utf-8-sig")
    return cfg
