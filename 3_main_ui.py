import os
from pathlib import Path
from datetime import datetime
from tkinter import messagebox, ttk

import cv2
import customtkinter as ctk
import mysql.connector
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
TRAINER_FILE = BASE_DIR / "trainer" / "trainer.yml"
STUDENTS_FILE = BASE_DIR / "students.txt"

load_dotenv(BASE_DIR / ".env")

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "attendance_system"),
}

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class ProAttendance(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()
        self.title("AI Smart Attendance - Pro Edition")
        self.geometry("600x850")

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.main_frame = ctk.CTkFrame(
            self,
            corner_radius=20,
            border_width=2,
            border_color="#3d3d3d",
        )
        self.main_frame.grid(row=0, column=0, padx=40, pady=40, sticky="nsew")
        self.main_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            self.main_frame,
            text="FACIAL BIOMETRIC",
            font=("Orbitron", 28, "bold"),
            text_color="#1f538d",
        ).pack(pady=(30, 5))

        ctk.CTkLabel(
            self.main_frame,
            text="Smart Attendance Management",
            font=("Century Gothic", 14),
            text_color="gray",
        ).pack(pady=(0, 30))

        self.create_input_field(
            "Select Branch:",
            [
                "Computer Science and Engineering",
                "Information Technology",
                "Electronics Engineering",
            ],
            "branch",
        )
        self.create_input_field(
            "Select Semester:",
            ["1st Sem", "2nd Sem", "3rd Sem", "4th Sem", "5th Sem", "6th Sem"],
            "semester",
        )
        self.create_input_field(
            "Select Teacher:",
            ["Sujeet Yadav", "Vinod Yadav", "Pankaj Tripathi"],
            "teacher",
        )

        self.btn_scan = ctk.CTkButton(
            self.main_frame,
            text="START AI SCANNER",
            command=self.start_camera,
            font=("Roboto", 18, "bold"),
            height=55,
            width=350,
            fg_color="#1f538d",
            hover_color="#163e69",
        )
        self.btn_scan.pack(pady=(40, 10))

        self.btn_view = ctk.CTkButton(
            self.main_frame,
            text="VIEW ATTENDANCE LOGS",
            command=self.open_attendance_window,
            font=("Roboto", 16, "bold"),
            height=50,
            width=350,
            fg_color="#28a745",
            hover_color="#218838",
        )
        self.btn_view.pack(pady=10)

        self.status = ctk.CTkLabel(
            self.main_frame,
            text="● System Ready",
            text_color="#00FF00",
            font=("Consolas", 14),
        )
        self.status.pack(pady=20)

    def create_input_field(self, label_text, values, attr_name) -> None:
        ctk.CTkLabel(
            self.main_frame,
            text=label_text,
            font=("Century Gothic", 13, "bold"),
        ).pack(pady=(10, 2), padx=75, anchor="w")

        combo = ctk.CTkComboBox(
            self.main_frame,
            values=values,
            width=400,
            height=45,
        )
        combo.pack(pady=(0, 10))
        combo.set(f"Choose {label_text.split()[1]}")
        setattr(self, attr_name, combo)

    def get_connection(self):
        return mysql.connector.connect(**DB_CONFIG)

    def open_attendance_window(self) -> None:
        records_win = ctk.CTkToplevel(self)
        records_win.title("Branch-wise Attendance Logs")
        records_win.geometry("1000x650")
        records_win.attributes("-topmost", True)

        tabview = ctk.CTkTabview(records_win, width=950, height=600)
        tabview.pack(padx=20, pady=20, expand=True, fill="both")

        branches = [
            "Computer Science and Engineering",
            "Information Technology",
            "Electronics Engineering",
        ]

        for branch_name in branches:
            tab = tabview.add(branch_name)
            table_frame = ctk.CTkFrame(tab)
            table_frame.pack(expand=True, fill="both", padx=10, pady=10)

            columns = ("ID", "Student Name", "Semester", "Teacher", "Date & Time")
            tree = ttk.Treeview(table_frame, columns=columns, show="headings")

            style = ttk.Style()
            style.theme_use("clam")
            style.configure(
                "Treeview",
                background="#2b2b2b",
                foreground="white",
                fieldbackground="#2b2b2b",
                rowheight=35,
            )
            style.map("Treeview", background=[("selected", "#1f538d")])

            for column in columns:
                tree.heading(column, text=column)
                tree.column(column, width=150, anchor="center")

            tree.pack(side="left", expand=True, fill="both")

            scrollbar = ttk.Scrollbar(
                table_frame,
                orient="vertical",
                command=tree.yview,
            )
            tree.configure(yscrollcommand=scrollbar.set)
            scrollbar.pack(side="right", fill="y")

            try:
                conn = self.get_connection()
                cursor = conn.cursor()
                cursor.execute(
                    """
                    SELECT id, student_name, semester, teacher_name, date_time
                    FROM attendance
                    WHERE branch = %s
                    ORDER BY date_time DESC
                    """,
                    (branch_name,),
                )
                for row in cursor.fetchall():
                    tree.insert("", "end", values=row)
                cursor.close()
                conn.close()
            except Exception as error:
                messagebox.showerror(
                    "Database Error",
                    f"Could not load attendance records:\n{error}",
                )

    def mark_in_db(self, name, branch, semester, teacher) -> bool:
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO attendance
                    (student_name, branch, semester, teacher_name, date_time)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (name, branch, semester, teacher, datetime.now()),
            )
            conn.commit()
            cursor.close()
            conn.close()
            return True
        except Exception as error:
            messagebox.showerror(
                "Database Error",
                f"Database connection failed:\n{error}",
            )
            return False

    def load_student_names(self) -> list[str]:
        if not STUDENTS_FILE.exists():
            raise FileNotFoundError(
                "students.txt not found. Copy students.example.txt to students.txt."
            )
        return [
            line.strip()
            for line in STUDENTS_FILE.read_text(encoding="utf-8").splitlines()
        ]

    def start_camera(self) -> None:
        branch = self.branch.get()
        semester = self.semester.get()
        teacher = self.teacher.get()

        if "Choose" in branch or "Choose" in semester or "Choose" in teacher:
            messagebox.showwarning(
                "Input Error",
                "Please select branch, semester, and teacher.",
            )
            return

        if not TRAINER_FILE.exists():
            messagebox.showerror(
                "Missing Model",
                "trainer/trainer.yml not found. Run 2_train.py first.",
            )
            return

        try:
            names = self.load_student_names()
        except Exception as error:
            messagebox.showerror("Student File Error", str(error))
            return

        recognizer = cv2.face.LBPHFaceRecognizer_create()
        recognizer.read(str(TRAINER_FILE))

        face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        )

        camera = cv2.VideoCapture(0)
        if not camera.isOpened():
            messagebox.showerror("Camera Error", "Camera could not be opened.")
            return

        self.status.configure(text="● SCANNER ACTIVE", text_color="yellow")

        try:
            while True:
                ok, frame = camera.read()
                if not ok:
                    break

                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                faces = face_cascade.detectMultiScale(gray, 1.2, 5)

                for x, y, width, height in faces:
                    face_id, confidence = recognizer.predict(
                        gray[y : y + height, x : x + width]
                    )

                    if confidence < 75 and 0 <= face_id < len(names):
                        name = names[face_id]

                        if self.mark_in_db(name, branch, semester, teacher):
                            cv2.rectangle(
                                frame,
                                (x, y),
                                (x + width, y + height),
                                (0, 255, 0),
                                2,
                            )
                            cv2.putText(
                                frame,
                                f"HI {name}",
                                (x, y - 10),
                                cv2.FONT_HERSHEY_SIMPLEX,
                                0.8,
                                (0, 255, 0),
                                2,
                            )
                            cv2.imshow("AI Face Scanner", frame)
                            cv2.waitKey(2000)
                            messagebox.showinfo(
                                "Success",
                                f"Attendance marked for {name}.",
                            )
                            return
                    else:
                        cv2.rectangle(
                            frame,
                            (x, y),
                            (x + width, y + height),
                            (0, 0, 255),
                            2,
                        )
                        cv2.putText(
                            frame,
                            "Unknown Identity",
                            (x, y - 10),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.8,
                            (0, 0, 255),
                            2,
                        )

                cv2.imshow("AI Face Scanner", frame)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break
        finally:
            camera.release()
            cv2.destroyAllWindows()
            self.status.configure(text="● System Ready", text_color="#00FF00")


if __name__ == "__main__":
    app = ProAttendance()
    app.mainloop()
