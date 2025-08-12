import tkinter as tk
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

        self.questions = [
            {
                "images": [
                    "assets/second_training/sky.png",
                    "assets/second_training/grass.png",
                    "assets/second_training/water.png",
                    "assets/second_training/mountain.png"
                ],
                "correct": 0,
                "question_text": "¿Cuál es el cielo?"
            },
            {
                "images": [
                    "assets/second_training/cat.png",
                    "assets/second_training/dog.png",
                    "assets/second_training/bird.png",
                    "assets/second_training/fish.png"
                ],
                "correct": 1,
                "question_text": "¿Cuál es el perro?"
            },
            # Add more questions here...
        ]

        self.ask_user_info()

    def ask_user_info(self):
        self.clear_frame()

        container = tk.Frame(self, bg="#040323")
        container.place(relx=0.5, rely=0.5, anchor='center')

        tk.Label(container, text="Ingrese su número de reloj:", fg="white", bg="#040323", font=("Arial", 16)).pack(pady=10)
        self.clock_entry = tk.Entry(container, font=("Arial", 16))
        self.clock_entry.pack(pady=5)

        tk.Label(container, text="Ingrese su nombre:", fg="white", bg="#040323", font=("Arial", 16)).pack(pady=10)
        self.name_entry = tk.Entry(container, font=("Arial", 16))
        self.name_entry.pack(pady=5)

        tk.Button(container, text="Continuar", command=self.save_user, font=("Arial", 16), bg="#070543", fg="white").pack(pady=20)

    def save_user(self):
        clock_number = self.clock_entry.get().strip()
        name = self.name_entry.get().strip()

        if not clock_number or not name:
            return  # silently ignore or you can add inline warning label if needed

        conn = sqlite3.connect("database/users.db")
        cursor = conn.cursor()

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
        self.photo_images = []

        container = tk.Frame(self, bg="#040323")
        container.place(relx=0.5, rely=0.5, anchor='center')

        tk.Label(container, text=f"Pregunta {self.current_q + 1} de {len(self.questions)}", fg="white", bg="#040323", font=("Arial", 20)).pack(pady=(0, 10))

        tk.Label(container, text=question.get("question_text", "Seleccione la imagen correcta"), fg="white", bg="#040323", font=("Arial", 18)).pack(pady=(0, 25))

        images_frame = tk.Frame(container, bg="#040323")
        images_frame.pack()

        for idx, img_path in enumerate(question["images"]):
            if not os.path.exists(img_path):
                tk.Label(images_frame, text=f"Imagen no encontrada:\n{img_path}", fg="red", bg="#040323").grid(row=0, column=idx, padx=15)
                continue

            img = tk.PhotoImage(file=img_path)
            self.photo_images.append(img)
            btn = tk.Button(images_frame, image=img, command=lambda i=idx: self.check_answer(i), bd=3, relief="raised")
            btn.grid(row=0, column=idx, padx=15, pady=15)

    def check_answer(self, selected_index):
        self.attempts += 1
        correct_index = self.questions[self.current_q]["correct"]

        if selected_index == correct_index:
            self.correct_count += 1
            self.current_q += 1
            self.start_quiz()
        else:
            # For wrong answer just stay on same question silently (or you can add inline feedback)
            pass

    def show_results(self):
        self.clear_frame()
        container = tk.Frame(self, bg="#040323")
        container.place(relx=0.5, rely=0.5, anchor='center')

        tk.Label(container, text="Resultados", fg="white", bg="#040323", font=("Arial", 24)).pack(pady=30)
        tk.Label(container, text=f"Intentos: {self.attempts}", fg="white", bg="#040323", font=("Arial", 18)).pack(pady=10)
        tk.Label(container, text=f"Respuestas Correctas: {self.correct_count} de {len(self.questions)}", fg="white", bg="#040323", font=("Arial", 18)).pack(pady=10)

        self.save_results()

        tk.Button(container, text="Cerrar", command=self.destroy, font=("Arial", 16), bg="#070543", fg="white").pack(pady=40)

    def save_results(self):
        conn = sqlite3.connect("database/users.db")
        cursor = conn.cursor()

        cursor.execute("""
            SELECT attempts, score FROM training_two_results WHERE user_id=?
            ORDER BY attempts DESC LIMIT 1
        """, (self.user_id,))
        row = cursor.fetchone()

        attempts = 1
        if row:
            attempts = row[0] + 1  # increment attempts

        # Use self.correct_count as the score
        cursor.execute("""
            INSERT INTO training_two_results (user_id, score, attempts, date)
            VALUES (?, ?, ?, ?)
        """, (self.user_id, self.correct_count, attempts, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))

        conn.commit()
        conn.close()

        
    def clear_frame(self):
        for widget in self.winfo_children():
            widget.destroy()
