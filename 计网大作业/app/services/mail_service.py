from app.models.entities import EmailItem
from app.services.pop3_client import POP3Client
from app.services.smtp_client import SMTPClient


class MailService:
    def __init__(self, repo):
        self.repo = repo

    def send_mail(self, account, recipients: str, subject: str, body: str):
        to_addrs = [x.strip() for x in recipients.split(",") if x.strip()]
        if not to_addrs:
            raise ValueError("收件人不能为空")

        client = SMTPClient(account.smtp_host, account.smtp_port, account.smtp_ssl)
        client.send_mail(account.email, to_addrs, subject, body, account.email, account.password)

        sent = EmailItem(
            id=None,
            account_id=account.id,
            uid=f"local-sent-{subject}-{len(body)}",
            msg_num=0,
            folder="sent",
            sender=account.email,
            recipients=recipients,
            subject=subject,
            date_text="本地发送",
            body=body,
            raw_content=body,
        )
        self.repo.upsert_email(sent)

    def fetch_mail(self, account):
        client = POP3Client(account.pop3_host, account.pop3_port, account.pop3_ssl)
        mails = client.fetch_all(account.email, account.password)
        for m in mails:
            item = EmailItem(
                id=None,
                account_id=account.id,
                uid=m["uid"],
                msg_num=m["msg_num"],
                folder="inbox",
                sender=m["sender"],
                recipients=m.get("recipients", ""),
                subject=m["subject"] or "(无主题)",
                date_text=m["date_text"],
                body=m["body"],
                raw_content=m["raw_content"],
            )
            self.repo.upsert_email(item)
        return len(mails)

    def delete_local(self, email_id: int):
        self.repo.soft_delete_email(email_id)

    def delete_server(self, account, msg_num: int):
        client = POP3Client(account.pop3_host, account.pop3_port, account.pop3_ssl)
        return client.delete_message(account.email, account.password, msg_num)
