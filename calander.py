import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import csv
import os
from tkcalendar import Calendar

CSV_FILE = "team_tasks.csv"

class TeamTaskApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Team Task Tracker")
        self.geometry("1920x1080")
        self.configure(bg="#f9fafb")

        # Team members
        self.team_members = ["Prem", "Anirudh", "Harshitha", "Deepak", "Nitish", "Others"]

        self.create_layout()
        self.load_tasks_for_date()

    def create_layout(self):
        # ---------------- Calendar ----------------
        cal_frame = tk.Frame(self, bg="#f9fafb", width=1000)
        cal_frame.pack(side="left", fill="y", padx=20, pady=20)
        cal_frame.pack_propagate(False)

        self.cal = Calendar(
            cal_frame,
            selectmode="day",
            date_pattern="yyyy-mm-dd",
            font=("Segoe UI", 28, "bold"),
            background="#660A24",
            selectbackground="#0078D7",
            headersbackground="#0078D7",
            headersforeground="white",
            normalbackground="white",
            weekendbackground="#f5f5f5",
            width=30,
            height=15
        )
        self.cal.pack(fill="both", expand=True)
        self.cal.bind("<<CalendarSelected>>", lambda e: self.load_tasks_for_date())

        # ---------------- Right Frame ----------------
        right_frame = tk.Frame(self, bg="#ffffff", bd=2, relief="ridge")
        right_frame.pack(side="right", fill="both", expand=True, padx=20, pady=20)

        # Member selection
        tk.Label(right_frame, text="Select Member:", font=("Segoe UI", 14, "bold"), bg="#ffffff").pack(pady=5)
        self.selected_member = tk.StringVar()
        self.member_dropdown = ttk.Combobox(right_frame, values=self.team_members,
                                            textvariable=self.selected_member, state="readonly",
                                            font=("Segoe UI", 12))
        self.member_dropdown.pack(pady=5)
        self.member_dropdown.current(0)
        self.member_dropdown.bind("<<ComboboxSelected>>", lambda e: self.load_tasks_for_date())

        # View option
        self.view_option = tk.StringVar(value="By Person")
        view_frame = tk.Frame(right_frame, bg="#ffffff")
        view_frame.pack(pady=5)
        tk.Radiobutton(view_frame, text="By Person", variable=self.view_option, value="By Person",
                       bg="#ffffff", font=("Segoe UI", 12), command=self.load_tasks_for_date).pack(side="left", padx=5)
        tk.Radiobutton(view_frame, text="All", variable=self.view_option, value="All",
                       bg="#ffffff", font=("Segoe UI", 12), command=self.load_tasks_for_date).pack(side="left", padx=5)

        # ---------------- List Options ----------------
        list_frame = tk.Frame(right_frame, bg="#ffffff")
        list_frame.pack(pady=5)
        tk.Button(list_frame, text="Numbered List", bg="#4CAF50", fg="white", font=("Segoe UI", 12),
                  command=self.insert_numbered_list).pack(side="left", padx=5)
        tk.Button(list_frame, text="Bullet List", bg="#9C27B0", fg="white", font=("Segoe UI", 12),
                  command=self.insert_bullet_list).pack(side="left", padx=5)

        # Task text area
        self.text_area = tk.Text(
            right_frame,
            font=("Segoe UI", 14),
            height=20,
            width=30,
            wrap="word"
        )
        self.text_area.pack(padx=20, pady=10, expand=True, fill="both")

        # Bind Enter key for auto increment
        self.text_area.bind("<Return>", self.auto_list)

        # Buttons
        button_frame = tk.Frame(right_frame, bg="#ffffff")
        button_frame.pack(pady=10)
        tk.Button(button_frame, text="💾 Save Task", bg="#2196F3", fg="white", font=("Segoe UI", 12, "bold"),
                  command=self.save_task).pack(side="left", padx=5)
        tk.Button(button_frame, text="📤 Export CSV", bg="#FF9800", fg="white", font=("Segoe UI", 12, "bold"),
                  command=self.export_csv).pack(side="left", padx=5)
        tk.Button(button_frame, text="🧹 Clear All", bg="#f44336", fg="white", font=("Segoe UI", 12, "bold"),
                  command=self.clear_tasks).pack(side="left", padx=5)

    # ---------------- Core Functionalities ----------------
    def save_task(self):
        date = self.cal.get_date()
        member = self.selected_member.get()
        task = self.text_area.get("1.0", tk.END).strip()
        if not task:
            messagebox.showwarning("Empty Task", "Write some task first!")
            return

        # Append to CSV
        file_exists = os.path.isfile(CSV_FILE)
        with open(CSV_FILE, mode='a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            if not file_exists:
                writer.writerow(["Date", "Person", "Task"])
            writer.writerow([date, member, task])

        messagebox.showinfo("Saved", f"Task saved for {member} on {date}")
        self.load_tasks_for_date()

    def load_tasks_for_date(self):
        self.text_area.delete("1.0", tk.END)
        date = self.cal.get_date()
        if not os.path.isfile(CSV_FILE):
            return

        tasks_to_show = []
        with open(CSV_FILE, mode='r', newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row["Date"] == date:
                    if self.view_option.get() == "By Person" and row["Person"] == self.selected_member.get():
                        tasks_to_show.append(row["Task"])
                    elif self.view_option.get() == "All":
                        tasks_to_show.append(f"{row['Person']}: {row['Task']}")

        self.text_area.insert(tk.END, "\n\n".join(tasks_to_show))

    def export_csv(self):
        if not os.path.isfile(CSV_FILE):
            messagebox.showwarning("No Tasks", "No tasks to export yet.")
            return
        dst_file = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files","*.csv")])
        if dst_file:
            import shutil
            shutil.copy(CSV_FILE, dst_file)
            messagebox.showinfo("Exported", f"CSV exported to {dst_file}")

    def clear_tasks(self):
        if messagebox.askyesno("Confirm", "Clear all tasks? This cannot be undone."):
            if os.path.isfile(CSV_FILE):
                os.remove(CSV_FILE)
            self.text_area.delete("1.0", tk.END)
            messagebox.showinfo("Cleared", "All tasks cleared.")

    # ---------------- Numbered / Bullet List ----------------
    def insert_numbered_list(self):
        content = self.text_area.get("1.0", tk.END).strip()
        if content:
            lines = content.split("\n")
            numbered = [f"{i+1}. {line}" for i, line in enumerate(lines)]
            self.text_area.delete("1.0", tk.END)
            self.text_area.insert(tk.END, "\n".join(numbered))
        else:
            self.text_area.insert(tk.INSERT, "1. ")

    def insert_bullet_list(self):
        content = self.text_area.get("1.0", tk.END).strip()
        if content:
            lines = content.split("\n")
            bulleted = [f"• {line}" for line in lines]
            self.text_area.delete("1.0", tk.END)
            self.text_area.insert(tk.END, "\n".join(bulleted))
        else:
            self.text_area.insert(tk.INSERT, "• ")

    # ---------------- Auto Increment Enter ----------------
    def auto_list(self, event):
        index = self.text_area.index("insert")
        line_start = f"{index.split('.')[0]}.0"
        line_text = self.text_area.get(line_start, f"{line_start} lineend").strip()

        insert_text = "\n"

        if line_text.startswith("• "):
            insert_text += "• "
        elif line_text and line_text[0].isdigit() and ". " in line_text:
            num = line_text.split(". ")[0]
            try:
                next_num = int(num) + 1
                insert_text += f"{next_num}. "
            except:
                insert_text += ""
        # Insert new line with bullet/number
        self.text_area.insert("insert", insert_text)
        return "break"  # prevent default newline

if __name__ == "__main__":
    app = TeamTaskApp()
    app.mainloop()
