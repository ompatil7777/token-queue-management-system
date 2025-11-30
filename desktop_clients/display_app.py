import json
import tkinter as tk
from tkinter import ttk

import requests

BACKEND_BASE_URL = "http://localhost:8000"
REFRESH_MS = 3000


class DisplayApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Queue Display")

        self.current_list = tk.Listbox(self, font=("Arial", 24))
        self.current_list.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.next_list = tk.Listbox(self, font=("Arial", 18))
        self.next_list.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.refresh()

    def refresh(self):
        url = f"{BACKEND_BASE_URL}/display/"
        resp = requests.get(url, headers={"Accept": "application/json"})
        if resp.status_code == 200:
            data = resp.json()
            self.current_list.delete(0, tk.END)
            for item in data.get("current", []):
                self.current_list.insert(tk.END, f"{item['full_code']} @ {item['counter']}")

            self.next_list.delete(0, tk.END)
            for item in data.get("upcoming", []):
                self.next_list.insert(tk.END, f"{item['full_code']} ({item['service']})")

        self.after(REFRESH_MS, self.refresh)


if __name__ == "__main__":
    app = DisplayApp()
    app.mainloop()
