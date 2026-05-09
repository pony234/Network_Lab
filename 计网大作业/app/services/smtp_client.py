import base64
import socket
import ssl
from email.utils import formatdate
from typing import List, Tuple


class SMTPClient:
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

    def _read_response(self) -> Tuple[int, List[str]]:
        lines = []
        first = self.reader.readline().decode("utf-8", errors="replace").rstrip("\r\n")
        if not first:
            raise RuntimeError("SMTP server closed connection")
        lines.append(first)
        code = int(first[:3])
        while len(lines[-1]) >= 4 and lines[-1][3] == "-":
            line = self.reader.readline().decode("utf-8", errors="replace").rstrip("\r\n")
            lines.append(line)
        return code, lines

    def _send_line(self, text: str):
        self.writer.write((text + "\r\n").encode("utf-8"))
        self.writer.flush()

    def send_mail(self, from_addr: str, to_addrs: List[str], subject: str, body: str, username: str, password: str):
        self._connect()
        try:
            code, _ = self._read_response()
            if code != 220:
                raise RuntimeError("SMTP greet failed")

            self._send_line("EHLO localhost")
            code, lines = self._read_response()
            if code != 250:
                self._send_line("HELO localhost")
                code, _ = self._read_response()
                if code != 250:
                    raise RuntimeError("SMTP EHLO/HELO failed")

            if (not self.use_ssl) and any("STARTTLS" in x.upper() for x in lines):
                self._send_line("STARTTLS")
                code, _ = self._read_response()
                if code == 220:
                    ctx = ssl.create_default_context()
                    self.sock = ctx.wrap_socket(self.sock, server_hostname=self.host)
                    self.reader = self.sock.makefile("rb")
                    self.writer = self.sock.makefile("wb")
                    self._send_line("EHLO localhost")
                    code, _ = self._read_response()
                    if code != 250:
                        raise RuntimeError("EHLO after STARTTLS failed")

            self._send_line("AUTH LOGIN")
            code, _ = self._read_response()
            if code != 334:
                raise RuntimeError("SMTP AUTH not accepted")
            self._send_line(base64.b64encode(username.encode()).decode())
            code, _ = self._read_response()
            if code != 334:
                raise RuntimeError("SMTP username rejected")
            self._send_line(base64.b64encode(password.encode()).decode())
            code, resp = self._read_response()
            if code != 235:
                raise RuntimeError("SMTP auth failed: " + " | ".join(resp))

            self._send_line(f"MAIL FROM:<{from_addr}>")
            code, _ = self._read_response()
            if code != 250:
                raise RuntimeError("MAIL FROM failed")

            for addr in to_addrs:
                self._send_line(f"RCPT TO:<{addr.strip()}>")
                code, _ = self._read_response()
                if code not in (250, 251):
                    raise RuntimeError(f"RCPT TO failed: {addr}")

            self._send_line("DATA")
            code, _ = self._read_response()
            if code != 354:
                raise RuntimeError("DATA command rejected")

            headers = [
                f"From: {from_addr}",
                f"To: {', '.join(a.strip() for a in to_addrs)}",
                f"Subject: {subject}",
                f"Date: {formatdate(localtime=True)}",
                "MIME-Version: 1.0",
                "Content-Type: text/plain; charset=utf-8",
                "Content-Transfer-Encoding: 8bit",
                "",
            ]
            data = "\r\n".join(headers) + body + "\r\n.\r\n"
            self.writer.write(data.encode("utf-8", errors="replace"))
            self.writer.flush()

            code, resp = self._read_response()
            if code != 250:
                raise RuntimeError("Send mail failed: " + " | ".join(resp))

            self._send_line("QUIT")
            self._read_response()
        finally:
            if self.writer:
                self.writer.close()
            if self.reader:
                self.reader.close()
            if self.sock:
                self.sock.close()
