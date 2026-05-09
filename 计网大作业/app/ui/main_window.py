import tkinter as tk
from tkinter import ttk, messagebox

from app.models.entities import MailAccount


class MailClientApp(tk.Tk):
    def __init__(self, repo, mail_service):
        super().__init__()
        self.repo = repo
        self.mail_service = mail_service
        self.account = None
        self.title("Socket SMTP+POP3 邮件客户端")
        self.geometry("1050x620")
        self.minsize(980, 580)
        self.login_frame = None
        self.main_frame = None
        self.table = None
        self.folder_var = tk.StringVar(value="inbox")
        self._build_login()

    def _clear(self):
        for c in self.winfo_children():
            c.destroy()

    def _build_login(self):
        self._clear()
        frame = ttk.Frame(self, padding=20)
        frame.pack(fill="both", expand=True)
        self.login_frame = frame

        ttk.Label(frame, text="选择配置登录", font=("Microsoft YaHei", 15, "bold")).grid(row=0, column=0, sticky="w")
        self.account_combo = ttk.Combobox(frame, state="readonly", width=48)
        self.account_combo.grid(row=1, column=0, pady=10, sticky="w")
        ttk.Button(frame, text="刷新账号", command=self._load_accounts).grid(row=1, column=1, padx=6)
        ttk.Button(frame, text="登录", command=self._login_selected).grid(row=1, column=2)
        ttk.Button(frame, text="加载到表单", command=self._load_selected_to_form).grid(row=1, column=3, padx=6)

        sep = ttk.Separator(frame, orient="horizontal")
        sep.grid(row=2, column=0, columnspan=3, sticky="ew", pady=20)

        ttk.Label(frame, text="注册/修改邮箱配置", font=("Microsoft YaHei", 13, "bold")).grid(row=3, column=0, sticky="w")

        labels = [
            "配置名", "邮箱地址", "授权码/密码",
            "SMTP 服务器", "SMTP 端口", "SMTP SSL(1/0)",
            "POP3 服务器", "POP3 端口", "POP3 SSL(1/0)"
        ]
        self.register_entries = {}
        default_values = {
            "SMTP 端口": "465",
            "SMTP SSL(1/0)": "1",
            "POP3 端口": "995",
            "POP3 SSL(1/0)": "1",
        }

        for i, name in enumerate(labels):
            ttk.Label(frame, text=name).grid(row=4 + i, column=0, sticky="w", pady=3)
            entry = ttk.Entry(frame, width=52, show="*" if "密码" in name else None)
            entry.grid(row=4 + i, column=1, columnspan=2, sticky="w")
            if name in default_values:
                entry.insert(0, default_values[name])
            self.register_entries[name] = entry

        ttk.Button(frame, text="注册并保存", command=self._register_account).grid(row=13, column=1, sticky="w", pady=14)
        ttk.Button(frame, text="保存修改", command=self._update_account).grid(row=13, column=2, sticky="w", pady=14)
        self.editing_account_id = None
        self._load_accounts()

    def _load_accounts(self):
        accounts = self.repo.list_accounts()
        self.accounts = accounts
        self.account_combo["values"] = [f"{a.id} | {a.profile_name} | {a.email}" for a in accounts]
        if accounts:
            self.account_combo.current(0)

    def _login_selected(self):
        idx = self.account_combo.current()
        if idx < 0:
            messagebox.showwarning("提示", "请先选择一个账号")
            return
        self.account = self.accounts[idx]
        self._build_main()

    def _register_account(self):
        try:
            account = MailAccount(
                id=None,
                profile_name=self.register_entries["配置名"].get().strip(),
                email=self.register_entries["邮箱地址"].get().strip(),
                password=self.register_entries["授权码/密码"].get().strip(),
                smtp_host=self.register_entries["SMTP 服务器"].get().strip(),
                smtp_port=int(self.register_entries["SMTP 端口"].get().strip()),
                smtp_ssl=self.register_entries["SMTP SSL(1/0)"].get().strip() == "1",
                pop3_host=self.register_entries["POP3 服务器"].get().strip(),
                pop3_port=int(self.register_entries["POP3 端口"].get().strip()),
                pop3_ssl=self.register_entries["POP3 SSL(1/0)"].get().strip() == "1",
            )
            if not account.profile_name or not account.email or not account.password:
                raise ValueError("关键字段不能为空")
            self.repo.create_account(account)
            messagebox.showinfo("成功", "邮箱配置已保存")
            self.editing_account_id = None
            self._load_accounts()
        except Exception as e:
            messagebox.showerror("注册失败", str(e))

    def _load_selected_to_form(self):
        idx = self.account_combo.current()
        if idx < 0:
            messagebox.showwarning("提示", "请先选择一个账号")
            return
        account = self.accounts[idx]
        self.editing_account_id = account.id
        mapping = {
            "配置名": account.profile_name,
            "邮箱地址": account.email,
            "授权码/密码": account.password,
            "SMTP 服务器": account.smtp_host,
            "SMTP 端口": str(account.smtp_port),
            "SMTP SSL(1/0)": "1" if account.smtp_ssl else "0",
            "POP3 服务器": account.pop3_host,
            "POP3 端口": str(account.pop3_port),
            "POP3 SSL(1/0)": "1" if account.pop3_ssl else "0",
        }
        for key, value in mapping.items():
            self.register_entries[key].delete(0, "end")
            self.register_entries[key].insert(0, value)
        messagebox.showinfo("提示", "已加载账号配置到表单，修改后点“保存修改”")

    def _update_account(self):
        if self.editing_account_id is None:
            messagebox.showwarning("提示", "请先点击“加载到表单”选择要修改的账号")
            return
        try:
            account = MailAccount(
                id=self.editing_account_id,
                profile_name=self.register_entries["配置名"].get().strip(),
                email=self.register_entries["邮箱地址"].get().strip(),
                password=self.register_entries["授权码/密码"].get().strip(),
                smtp_host=self.register_entries["SMTP 服务器"].get().strip(),
                smtp_port=int(self.register_entries["SMTP 端口"].get().strip()),
                smtp_ssl=self.register_entries["SMTP SSL(1/0)"].get().strip() == "1",
                pop3_host=self.register_entries["POP3 服务器"].get().strip(),
                pop3_port=int(self.register_entries["POP3 端口"].get().strip()),
                pop3_ssl=self.register_entries["POP3 SSL(1/0)"].get().strip() == "1",
            )
            if not account.profile_name or not account.email or not account.password:
                raise ValueError("关键字段不能为空")
            self.repo.update_account(account)
            messagebox.showinfo("成功", "邮箱配置已更新")
            self._load_accounts()
        except Exception as e:
            messagebox.showerror("修改失败", str(e))

    def _build_main(self):
        self._clear()
        frame = ttk.Frame(self, padding=10)
        frame.pack(fill="both", expand=True)
        self.main_frame = frame

        top = ttk.Frame(frame)
        top.pack(fill="x")
        ttk.Label(top, text=f"当前账号: {self.account.profile_name} ({self.account.email})").pack(side="left")
        ttk.Button(top, text="退出登录", command=self._build_login).pack(side="right", padx=4)
        ttk.Button(top, text="写信", command=self._open_compose).pack(side="right", padx=4)
        ttk.Button(top, text="刷新接收", command=self._refresh_inbox).pack(side="right", padx=4)
        ttk.Button(top, text="删除本地", command=self._delete_local).pack(side="right", padx=4)

        toolbar = ttk.Frame(frame)
        toolbar.pack(fill="x", pady=8)
        ttk.Radiobutton(toolbar, text="收件箱", variable=self.folder_var, value="inbox", command=self._load_table).pack(side="left")
        ttk.Radiobutton(toolbar, text="发件箱", variable=self.folder_var, value="sent", command=self._load_table).pack(side="left")

        cols = ("id", "subject", "sender", "date", "msg")
        table = ttk.Treeview(frame, columns=cols, show="headings")
        table.heading("id", text="ID")
        table.heading("subject", text="主题")
        table.heading("sender", text="发件人")
        table.heading("date", text="时间")
        table.heading("msg", text="服务器序号")
        table.column("id", width=60)
        table.column("subject", width=380)
        table.column("sender", width=220)
        table.column("date", width=240)
        table.column("msg", width=90)
        table.pack(fill="both", expand=True)
        table.bind("<Double-1>", self._open_mail)
        self.table = table

        self._load_table()

    def _load_table(self):
        folder = self.folder_var.get()
        for i in self.table.get_children():
            self.table.delete(i)
        mails = self.repo.list_emails(self.account.id, folder)
        self.current_mails = {m.id: m for m in mails}
        for m in mails:
            self.table.insert("", "end", values=(m.id, m.subject, m.sender, m.date_text, m.msg_num))

    def _refresh_inbox(self):
        try:
            n = self.mail_service.fetch_mail(self.account)
            self.folder_var.set("inbox")
            self._load_table()
            messagebox.showinfo("完成", f"拉取完成，共处理 {n} 封邮件")
        except Exception as e:
            messagebox.showerror("收信失败", str(e))

    def _open_compose(self):
        win = tk.Toplevel(self)
        win.title("写信")
        win.geometry("700x520")
        ttk.Label(win, text="收件人(多个用逗号分隔)").pack(anchor="w", padx=10, pady=6)
        to_entry = ttk.Entry(win, width=90)
        to_entry.pack(fill="x", padx=10)
        ttk.Label(win, text="主题").pack(anchor="w", padx=10, pady=6)
        sub_entry = ttk.Entry(win, width=90)
        sub_entry.pack(fill="x", padx=10)
        ttk.Label(win, text="正文").pack(anchor="w", padx=10, pady=6)
        body_text = tk.Text(win, height=20)
        body_text.pack(fill="both", expand=True, padx=10, pady=4)

        def do_send():
            try:
                self.mail_service.send_mail(
                    self.account,
                    to_entry.get().strip(),
                    sub_entry.get().strip(),
                    body_text.get("1.0", "end-1c"),
                )
                self.folder_var.set("sent")
                self._load_table()
                messagebox.showinfo("成功", "邮件已发送")
                win.destroy()
            except Exception as e:
                messagebox.showerror("发送失败", str(e))

        ttk.Button(win, text="发送", command=do_send).pack(anchor="e", padx=10, pady=10)

    def _selected_mail(self):
        sel = self.table.selection()
        if not sel:
            return None
        row = self.table.item(sel[0], "values")
        return self.current_mails.get(int(row[0]))

    def _open_mail(self, _evt=None):
        m = self._selected_mail()
        if not m:
            return
        win = tk.Toplevel(self)
        win.title("阅读邮件")
        win.geometry("820x560")
        ttk.Label(win, text=f"主题: {m.subject}", font=("Microsoft YaHei", 11, "bold")).pack(anchor="w", padx=10, pady=6)
        ttk.Label(win, text=f"发件人: {m.sender}").pack(anchor="w", padx=10)
        ttk.Label(win, text=f"收件人: {m.recipients}").pack(anchor="w", padx=10)
        ttk.Label(win, text=f"时间: {m.date_text}").pack(anchor="w", padx=10, pady=4)

        text = tk.Text(win)
        text.pack(fill="both", expand=True, padx=10, pady=10)
        text.insert("1.0", m.body)
        text.config(state="disabled")

        if m.folder == "inbox" and m.msg_num > 0:
            def delete_server():
                try:
                    ok = self.mail_service.delete_server(self.account, m.msg_num)
                    if ok:
                        messagebox.showinfo("完成", "服务器删除指令已发送（本次会话）")
                    else:
                        messagebox.showwarning("提示", "服务器删除失败")
                except Exception as e:
                    messagebox.showerror("失败", str(e))

            ttk.Button(win, text="同步删除服务器邮件", command=delete_server).pack(anchor="e", padx=10, pady=6)

    def _delete_local(self):
        m = self._selected_mail()
        if not m:
            messagebox.showwarning("提示", "请先选中一封邮件")
            return
        self.mail_service.delete_local(m.id)
        self._load_table()
        messagebox.showinfo("完成", "本地邮件已删除")
