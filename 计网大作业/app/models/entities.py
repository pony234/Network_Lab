from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class MailAccount:
    id: Optional[int]
    profile_name: str
    email: str
    password: str
    smtp_host: str
    smtp_port: int
    smtp_ssl: bool
    pop3_host: str
    pop3_port: int
    pop3_ssl: bool
    created_at: Optional[datetime] = None


@dataclass
class EmailItem:
    id: Optional[int]
    account_id: int
    uid: str
    msg_num: int
    folder: str
    sender: str
    recipients: str
    subject: str
    date_text: str
    body: str
    raw_content: str
    deleted: bool = False
    fetched_at: Optional[datetime] = None
