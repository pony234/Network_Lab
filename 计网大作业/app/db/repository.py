from typing import List, Optional

from app.models.entities import MailAccount, EmailItem


class MailRepository:
    def __init__(self, db):
        self.db = db

    def create_account(self, account: MailAccount) -> int:
        conn = self.db.connect()
        try:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO mail_accounts (
                    profile_name, email, password,
                    smtp_host, smtp_port, smtp_ssl,
                    pop3_host, pop3_port, pop3_ssl
                ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
                """,
                (
                    account.profile_name,
                    account.email,
                    account.password,
                    account.smtp_host,
                    account.smtp_port,
                    int(account.smtp_ssl),
                    account.pop3_host,
                    account.pop3_port,
                    int(account.pop3_ssl),
                ),
            )
            conn.commit()
            return cursor.lastrowid
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def list_accounts(self) -> List[MailAccount]:
        conn = self.db.connect()
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM mail_accounts ORDER BY id")
            rows = cursor.fetchall()
            return [
                MailAccount(
                    id=r["id"],
                    profile_name=r["profile_name"],
                    email=r["email"],
                    password=r["password"],
                    smtp_host=r["smtp_host"],
                    smtp_port=r["smtp_port"],
                    smtp_ssl=bool(r["smtp_ssl"]),
                    pop3_host=r["pop3_host"],
                    pop3_port=r["pop3_port"],
                    pop3_ssl=bool(r["pop3_ssl"]),
                    created_at=r["created_at"],
                )
                for r in rows
            ]
        finally:
            conn.close()

    def get_account(self, account_id: int) -> Optional[MailAccount]:
        conn = self.db.connect()
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM mail_accounts WHERE id=%s", (account_id,))
            r = cursor.fetchone()
            if not r:
                return None
            return MailAccount(
                id=r["id"],
                profile_name=r["profile_name"],
                email=r["email"],
                password=r["password"],
                smtp_host=r["smtp_host"],
                smtp_port=r["smtp_port"],
                smtp_ssl=bool(r["smtp_ssl"]),
                pop3_host=r["pop3_host"],
                pop3_port=r["pop3_port"],
                pop3_ssl=bool(r["pop3_ssl"]),
                created_at=r["created_at"],
            )
        finally:
            conn.close()

    def update_account(self, account: MailAccount) -> None:
        if account.id is None:
            raise ValueError("更新账号时 account.id 不能为空")
        conn = self.db.connect()
        try:
            cursor = conn.cursor()
            cursor.execute(
                """
                UPDATE mail_accounts
                SET
                    profile_name=%s,
                    email=%s,
                    password=%s,
                    smtp_host=%s,
                    smtp_port=%s,
                    smtp_ssl=%s,
                    pop3_host=%s,
                    pop3_port=%s,
                    pop3_ssl=%s
                WHERE id=%s
                """,
                (
                    account.profile_name,
                    account.email,
                    account.password,
                    account.smtp_host,
                    account.smtp_port,
                    int(account.smtp_ssl),
                    account.pop3_host,
                    account.pop3_port,
                    int(account.pop3_ssl),
                    account.id,
                ),
            )
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def upsert_email(self, email: EmailItem) -> None:
        conn = self.db.connect()
        try:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO emails (
                    account_id, uid, msg_num, folder,
                    sender, recipients, subject, date_text, body, raw_content, deleted
                ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                ON DUPLICATE KEY UPDATE
                    msg_num=VALUES(msg_num),
                    sender=VALUES(sender),
                    recipients=VALUES(recipients),
                    subject=VALUES(subject),
                    date_text=VALUES(date_text),
                    body=VALUES(body),
                    raw_content=VALUES(raw_content),
                    deleted=VALUES(deleted)
                """,
                (
                    email.account_id,
                    email.uid,
                    email.msg_num,
                    email.folder,
                    email.sender,
                    email.recipients,
                    email.subject,
                    email.date_text,
                    email.body,
                    email.raw_content,
                    int(email.deleted),
                ),
            )
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def list_emails(self, account_id: int, folder: str = "inbox") -> List[EmailItem]:
        conn = self.db.connect()
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(
                "SELECT * FROM emails WHERE account_id=%s AND folder=%s AND deleted=0 ORDER BY id DESC",
                (account_id, folder),
            )
            rows = cursor.fetchall()
            return [
                EmailItem(
                    id=r["id"],
                    account_id=r["account_id"],
                    uid=r["uid"],
                    msg_num=r["msg_num"],
                    folder=r["folder"],
                    sender=r["sender"],
                    recipients=r["recipients"],
                    subject=r["subject"],
                    date_text=r["date_text"],
                    body=r["body"],
                    raw_content=r["raw_content"],
                    deleted=bool(r["deleted"]),
                    fetched_at=r["fetched_at"],
                )
                for r in rows
            ]
        finally:
            conn.close()

    def soft_delete_email(self, email_id: int):
        conn = self.db.connect()
        try:
            cursor = conn.cursor()
            cursor.execute("UPDATE emails SET deleted=1 WHERE id=%s", (email_id,))
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()
