from app.db.database import Database
from app.db.repository import MailRepository
from app.services.mail_service import MailService
from app.ui.main_window import MailClientApp
from app.utils.config import load_config


def main():
    cfg = load_config("config.ini")
    db = Database(cfg["mysql"])
    db.init_schema()

    repo = MailRepository(db)
    service = MailService(repo)

    app = MailClientApp(repo, service)
    app.mainloop()


if __name__ == "__main__":
    main()
