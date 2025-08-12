import tkinter as tk
from tkinter import messagebox
import sqlite3
from datetime import datetime
import os

class launch_training_two(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title("Entrenamiento Dos")
        self.geometry("800x600")
        self.configure(background="#040323")
        self.state('zoomed')
        self.iconbitmap('assets/icons/ICON.ico')

        self.user_id = None
        self.attempts = 0
        self.correct_count = 0
        self.current_q = 0

        # Define your questions: each question is a dict with 4 images and the index of correct image
        self.questions = [
            {
                "images": [
                    "assets/second_training/sky.png",
                    "assets/second_training/grass.png",
                    "assets/second_training/water.png",
                    "assets/second_training/mountain.png"
                ],
                "correct": 0  # index of correct image
            },
            {
                "images": [
                    "assets/second_training/cat.png",
                    "assets/second_training/dog.png",
                    "assets/second_training/bird.png",
                    "assets/second_training/fish.png"
                ],
                "correct": 1
            },
            # Add more questions here...
        ]

        self.ask_user_info()

    def ask_user_info(self):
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
        if self.current_q >= len(self.questions):
            self.show_results()
            return

        question = self.questions[self.current_q]
        self.photo_images = []  # Keep references to avoid GC

        tk.Label(self, text=f"Pregunta {self.current_q +1} de {len(self.questions)}", fg="white", bg="#040323", font=("Arial", 20)).pack(pady=15)
        frame = tk.Frame(self, bg="#040323")
        frame.pack()

        for idx, img_path in enumerate(question["images"]):
            if not os.path.exists(img_path):
                tk.Label(frame, text=f"Imagen no encontrada:\n{img_path}", fg="red", bg="#040323").grid(row=0, column=idx, padx=15)
                continue

            img = tk.PhotoImage(file=img_path)
            self.photo_images.append(img)  # keep reference
            btn = tk.Button(frame, image=img, command=lambda i=idx: self.check_answer(i), bd=3, relief="raised")
            btn.grid(row=0, column=idx, padx=20, pady=20)

    def check_answer(self, selected_index):
        self.attempts += 1

        correct_index = self.questions[self.current_q]["correct"]

        if selected_index == correct_index:
            self.correct_count += 1
            messagebox.showinfo("Correcto", "¡Respuesta correcta!")
            self.current_q += 1
            self.start_quiz()
        else:
            messagebox.showerror("Incorrecto", "Respuesta incorrecta. Intenta de nuevo.")

    def show_results(self):
        self.clear_frame()
        tk.Label(self, text="Resultados", fg="white", bg="#040323", font=("Arial", 24)).pack(pady=30)
        tk.Label(self, text=f"Intentos: {self.attempts}", fg="white", bg="#040323", font=("Arial", 18)).pack(pady=10)
        tk.Label(self, text=f"Respuestas Correctas: {self.correct_count} de {len(self.questions)}",
                 fg="white", bg="#040323", font=("Arial", 18)).pack(pady=10)

        self.save_results()

        tk.Button(self, text="Cerrar", command=self.destroy, font=("Arial", 16), bg="#070543", fg="white").pack(pady=40)

    def save_results(self):
        conn = sqlite3.connect("database/users.db")
        cursor = conn.cursor()

        # Create table if not exists for this quiz results:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS training_two_results (
                user_id INTEGER PRIMARY KEY,
                attempts INTEGER,
                correct_count INTEGER,
                date TEXT,
                FOREIGN KEY(user_id) REFERENCES users(id)
            )
        """)

        # Check if user already has a result
        cursor.execute("SELECT attempts, correct_count FROM training_two_results WHERE user_id=?", (self.user_id,))
        row = cursor.fetchone()

        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        if row is None:
            cursor.execute("""
                INSERT INTO training_two_results (user_id, attempts, correct_count, date)
                VALUES (?, ?, ?, ?)
            """, (self.user_id, self.attempts, self.correct_count, now))
        else:
            # Update if current correct_count is higher or attempts is lower (better)
            # Adjust logic as needed:
            old_attempts, old_correct = row
            if (self.correct_count > old_correct) or (self.correct_count == old_correct and self.attempts < old_attempts):
                cursor.execute("""
                    UPDATE training_two_results
                    SET attempts=?, correct_count=?, date=?
                    WHERE user_id=?
                """, (self.attempts, self.correct_count, now, self.user_id))

        conn.commit()
        conn.close()

    def clear_frame(self):
        for widget in self.winfo_children():
            widget.destroy()
