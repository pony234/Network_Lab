import mysql.connector
from mysql.connector import Error


class Database:
    def __init__(self, config):
        self.config = config

    def connect(self):
        return mysql.connector.connect(
            host=self.config["host"],
            port=int(self.config["port"]),
            user=self.config["user"],
            password=self.config["password"],
            database=self.config["database"],
            autocommit=False,
        )

    def ensure_database(self):
        conn = mysql.connector.connect(
            host=self.config["host"],
            port=int(self.config["port"]),
            user=self.config["user"],
            password=self.config["password"],
            autocommit=True,
        )
        try:
            cursor = conn.cursor()
            cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS {self.config['database']} CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci"
            )
        finally:
            conn.close()

    def init_schema(self):
        self.ensure_database()
        conn = self.connect()
        try:
            cursor = conn.cursor()
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS mail_accounts (
                    id INT PRIMARY KEY AUTO_INCREMENT,
                    profile_name VARCHAR(64) NOT NULL UNIQUE,
                    email VARCHAR(128) NOT NULL,
                    password VARCHAR(256) NOT NULL,
                    smtp_host VARCHAR(128) NOT NULL,
                    smtp_port INT NOT NULL,
                    smtp_ssl TINYINT(1) NOT NULL DEFAULT 1,
                    pop3_host VARCHAR(128) NOT NULL,
                    pop3_port INT NOT NULL,
                    pop3_ssl TINYINT(1) NOT NULL DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS emails (
                    id INT PRIMARY KEY AUTO_INCREMENT,
                    account_id INT NOT NULL,
                    uid VARCHAR(128) NOT NULL,
                    msg_num INT NOT NULL,
                    folder VARCHAR(16) NOT NULL,
                    sender VARCHAR(256) NOT NULL,
                    recipients TEXT,
                    subject VARCHAR(512),
                    date_text VARCHAR(128),
                    body MEDIUMTEXT,
                    raw_content MEDIUMTEXT,
                    deleted TINYINT(1) NOT NULL DEFAULT 0,
                    fetched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE KEY uniq_account_uid (account_id, uid),
                    INDEX idx_account_folder (account_id, folder),
                    CONSTRAINT fk_emails_account FOREIGN KEY (account_id) REFERENCES mail_accounts(id) ON DELETE CASCADE
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
                """
            )
            conn.commit()
        except Error:
            conn.rollback()
            raise
        finally:
            conn.close()
