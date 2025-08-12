import tkinter as tk
from tkinter import messagebox
import sqlite3
from datetime import datetime

class launch_training_one(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title("Entrenamiento Uno")
        self.geometry("600x400")
        self.configure(background="#040323")
        self.state('zoomed')
        self.iconbitmap('assets/icons/ICON.ico')

        self.user_id = None
        self.questions = [
            ("¿De qué color es el cielo?", "azul"),
            ("¿Cuánto es 2 + 2?", "4"),
            ("¿En qué continente está México?", "américa")
        ]
        self.current_q = 0
        self.score = 0

        self.ask_user_info()

    def ask_user_info(self):
        """Ask for clock number and name"""
        self.clear_frame()

        tk.Label(self, text="Ingrese su número de reloj:", fg="white", bg="#040323", font=("Arial", 16)).pack(pady=10)
        self.clock_entry = tk.Entry(self, font=("Arial", 16))
        self.clock_entry.pack(pady=5)

        tk.Label(self, text="Ingrese su nombre:", fg="white", bg="#040323", font=("Arial", 16)).pack(pady=10)
        self.name_entry = tk.Entry(self, font=("Arial", 16))
        self.name_entry.pack(pady=5)

        tk.Button(self, text="Continuar", command=self.save_user, font=("Arial", 16), bg="#070543", fg="white").pack(pady=20)

    def save_user(self):
        clock_number = self.clock_entry.get().strip()
        name = self.name_entry.get().strip()

        if not clock_number or not name:
            messagebox.showwarning("Faltan datos", "Debe ingresar ambos campos.")
            return

        conn = sqlite3.connect("database/users.db")
        cursor = conn.cursor()

        # Check if user exists
        cursor.execute("SELECT id FROM users WHERE clock_number=?", (clock_number,))
        row = cursor.fetchone()
        if row:
            self.user_id = row[0]
        else:
            cursor.execute("INSERT INTO users (clock_number, name) VALUES (?, ?)", (clock_number, name))
            conn.commit()
            self.user_id = cursor.lastrowid

        conn.close()
        self.start_quiz()

    def start_quiz(self):
        self.clear_frame()
        q, _ = self.questions[self.current_q]
        tk.Label(self, text=q, fg="white", bg="#040323", font=("Arial", 20)).pack(pady=20)
        self.answer_entry = tk.Entry(self, font=("Arial", 16))
        self.answer_entry.pack(pady=10)
        self.respond_button = tk.Button(self, text="Responder", command=self.check_answer, font=("Arial", 16), bg="#070543", fg="white")
        self.respond_button.pack(pady=20)
        
    def check_answer(self):
        if self.current_q >= len(self.questions):
            return

        answer = self.answer_entry.get().strip().lower()
        correct = self.questions[self.current_q][1]
        if answer == correct:
            self.score += 1

        self.current_q += 1

        if self.current_q < len(self.questions):
            self.start_quiz()
        else:
            self.clear_frame()
            tk.Label(self, text=f"Terminaste! Tu puntaje: {self.score}/{len(self.questions)}",
                    fg="white", bg="#040323", font=("Arial", 24)).pack(pady=40)
            tk.Button(self, text="Cerrar", command=self.destroy,
                    font=("Arial", 16), bg="#070543", fg="white").pack(pady=20)
            self.save_results()


    def save_results(self):
        conn = sqlite3.connect("database/users.db")
        cursor = conn.cursor()

        # Check if user already has a result recorded
        cursor.execute("""
            SELECT score FROM training_one_results
            WHERE user_id=?
            ORDER BY score DESC
            LIMIT 1
        """, (self.user_id,))
        row = cursor.fetchone()

        if row is None:
            # No previous record, insert new
            cursor.execute("""
                INSERT INTO training_one_results (user_id, score, date)
                VALUES (?, ?, ?)
            """, (self.user_id, self.score, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        else:
            highest_score = row[0]
            if self.score > highest_score:
                # Update the record with the new higher score
                cursor.execute("""
                    UPDATE training_one_results
                    SET score = ?, date = ?
                    WHERE user_id = ? AND score = ?
                """, (self.score, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), self.user_id, highest_score))
            # else: do nothing, keep highest score

        conn.commit()
        conn.close()

    def clear_frame(self):
        for widget in self.winfo_children():
            widget.destroy()
