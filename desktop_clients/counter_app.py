import tkinter as tk
from tkinter import messagebox

import requests

BACKEND_BASE_URL = "http://localhost:8000"


class CounterApp(tk.Tk):
    def __init__(self, service_id: int):
        super().__init__()
        self.service_id = service_id

        self.title("Counter / Agent Console")

        self.current_token_var = tk.StringVar(value="-")

        tk.Label(self, text="Current Token:").pack(pady=10)
        tk.Label(self, textvariable=self.current_token_var, font=("Arial", 32, "bold")).pack(pady=10)

        tk.Button(self, text="Call Next", command=self.call_next).pack(pady=5)
        tk.Button(self, text="Mark Completed", command=lambda: self.update_status("completed")).pack(pady=5)
        tk.Button(self, text="Mark No-show", command=lambda: self.update_status("no_show")).pack(pady=5)

        self.current_token_id = None

    def call_next(self):
        url = f"{BACKEND_BASE_URL}/agent/service/{self.service_id}/next/"
        resp = requests.post(url)
        if resp.status_code == 200:
            data = resp.json()
            self.current_token_id = data.get("id")
            self.current_token_var.set(data.get("full_code", "-"))
        else:
            messagebox.showerror("Error", "Failed to call next token")

    def update_status(self, status: str):
        if not self.current_token_id:
            return
        url = f"{BACKEND_BASE_URL}/agent/token/{self.current_token_id}/{status}/"
        resp = requests.post(url)
        if resp.status_code == 200:
            self.current_token_var.set("-")
            self.current_token_id = None
        else:
            messagebox.showerror("Error", "Failed to update token status")


if __name__ == "__main__":
    app = CounterApp(service_id=1)
    app.mainloop()
