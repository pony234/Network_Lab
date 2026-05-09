import socket
import ssl
from email import message_from_string
from email.header import decode_header
from typing import Dict, List, Tuple


def decode_mime_text(text: str) -> str:
    if not text:
        return ""
    parts = decode_header(text)
    result = []
    for data, charset in parts:
        if isinstance(data, bytes):
            enc = charset or "utf-8"
            result.append(data.decode(enc, errors="replace"))
        else:
            result.append(data)
    return "".join(result)


class POP3Client:
    def __init__(self, host: str, port: int, use_ssl: bool = True, timeout: int = 15):
        self.host = host
        self.port = port
        self.use_ssl = use_ssl
        self.timeout = timeout
        self.sock = None
        self.reader = None
        self.writer = None

    def _connect(self):
        raw = socket.create_connection((self.host, self.port), timeout=self.timeout)
        if self.use_ssl:
            ctx = ssl.create_default_context()
            self.sock = ctx.wrap_socket(raw, server_hostname=self.host)
        else:
            self.sock = raw
        self.reader = self.sock.makefile("rb")
        self.writer = self.sock.makefile("wb")

    def _send(self, cmd: str):
        self.writer.write((cmd + "\r\n").encode("utf-8"))
        self.writer.flush()

    def _read_line(self) -> str:
        line = self.reader.readline().decode("utf-8", errors="replace").rstrip("\r\n")
        if not line:
            raise RuntimeError("POP3 server closed connection")
        return line

    def _read_multiline(self) -> List[str]:
        lines = []
        while True:
            line = self._read_line()
            if line == ".":
                break
            if line.startswith(".."):  # dot-stuffed
                line = line[1:]
            lines.append(line)
        return lines

    def fetch_all(self, username: str, password: str) -> List[Dict]:
        self._connect()
        try:
            greet = self._read_line()
            if not greet.startswith("+OK"):
                raise RuntimeError("POP3 greet failed")

            self._send(f"USER {username}")
            if not self._read_line().startswith("+OK"):
                raise RuntimeError("POP3 USER failed")

            self._send(f"PASS {password}")
            pass_resp = self._read_line()
            if not pass_resp.startswith("+OK"):
                raise RuntimeError("POP3 PASS failed")

            self._send("LIST")
            list_resp = self._read_line()
            if not list_resp.startswith("+OK"):
                raise RuntimeError("POP3 LIST failed")
            items = self._read_multiline()

            mails = []
            for line in items:
                msg_num = int(line.split()[0])

                self._send(f"UIDL {msg_num}")
                uidl = self._read_line()
                if not uidl.startswith("+OK"):
                    uid = f"msg-{msg_num}"
                else:
                    uid = uidl.split()[-1]

                self._send(f"RETR {msg_num}")
                retr = self._read_line()
                if not retr.startswith("+OK"):
                    continue
                raw_lines = self._read_multiline()
                raw_content = "\r\n".join(raw_lines)
                parsed = self._parse_email(raw_content)
                parsed["uid"] = uid
                parsed["msg_num"] = msg_num
                parsed["raw_content"] = raw_content
                mails.append(parsed)

            self._send("QUIT")
            self._read_line()
            return mails
        finally:
            if self.writer:
                self.writer.close()
            if self.reader:
                self.reader.close()
            if self.sock:
                self.sock.close()

    def delete_message(self, username: str, password: str, msg_num: int) -> bool:
        self._connect()
        try:
            if not self._read_line().startswith("+OK"):
                return False
            self._send(f"USER {username}")
            if not self._read_line().startswith("+OK"):
                return False
            self._send(f"PASS {password}")
            if not self._read_line().startswith("+OK"):
                return False
            self._send(f"DELE {msg_num}")
            ok = self._read_line().startswith("+OK")
            self._send("QUIT")
            self._read_line()
            return ok
        finally:
            if self.writer:
                self.writer.close()
            if self.reader:
                self.reader.close()
            if self.sock:
                self.sock.close()

    def _parse_email(self, raw: str) -> Dict:
        msg = message_from_string(raw)
        subject = decode_mime_text(msg.get("Subject", ""))
        sender = decode_mime_text(msg.get("From", ""))
        recipients = decode_mime_text(msg.get("To", ""))
        date_text = msg.get("Date", "")

        body = ""
        if msg.is_multipart():
            for part in msg.walk():
                ctype = part.get_content_type()
                disp = str(part.get("Content-Disposition", ""))
                if ctype == "text/plain" and "attachment" not in disp:
                    charset = part.get_content_charset() or "utf-8"
                    payload = part.get_payload(decode=True)
                    if payload:
                        body = payload.decode(charset, errors="replace")
                        break
        else:
            charset = msg.get_content_charset() or "utf-8"
            payload = msg.get_payload(decode=True)
            if payload:
                body = payload.decode(charset, errors="replace")
            else:
                body = msg.get_payload()

        return {
            "subject": subject,
            "sender": sender,
            "recipients": recipients,
            "date_text": date_text,
            "body": body,
        }
