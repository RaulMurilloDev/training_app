import tkinter as tk
from tkinter import messagebox
import sqlite3
from datetime import datetime

class launch_training_one(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title("Entrenamiento Uno - Arnés de Cables y Electricidad")
        self.configure(background="#040323")
        self.state('zoomed')
        self.iconbitmap('assets/icons/ICON.ico')

        self.user_id = None
        self.attempts = 0   # Count attempts per user

        self.questions = [
            ("¿Qué significa el código de color 'BK' en un diagrama de cableado?",
             ["Negro", "Blanco", "Azul", "Rojo"], "Negro"),
            ("En un arnés de cableado, el cable rojo suele indicar:",
             ["Masa", "Señal de sensor", "Alimentación positiva", "Iluminación"], "Alimentación positiva"),
            ("¿Qué instrumento se usa para medir continuidad en un cable?",
             ["Multímetro", "Amperímetro", "Voltímetro", "Osciloscopio"], "Multímetro"),
            ("En un sistema de 12V, un cable amarillo generalmente se usa para:",
             ["Masa", "Accesorios", "Iluminación", "Señal negativa"], "Accesorios"),
            ("¿Qué tipo de conector se utiliza comúnmente para sensores de motor?",
             ["Conector rápido", "Conector sellado", "Terminal de anillo", "Empalme"], "Conector sellado"),
            ("Si un cable presenta resistencia infinita, significa que está:",
             ["En corto", "Abierto", "A tierra", "Sobrecargado"], "Abierto"),
            ("En un arnés, el código 'GY' indica que el cable es de color:",
             ["Gris", "Amarillo", "Verde", "Marrón"], "Gris"),
            ("¿Qué componente protege el circuito contra sobrecorriente?",
             ["Fusible", "Relé", "Resistor", "Interruptor"], "Fusible"),
            ("En un vehículo, el bus CAN se utiliza para:",
             ["Cargar la batería", "Comunicación entre módulos", "Encender luces", "Controlar frenos"], "Comunicación entre módulos"),
            ("¿Qué herramienta se usa para crimpar terminales en un arnés?",
             ["Soldador", "Crimpadora", "Destornillador", "Pelacables"], "Crimpadora")
        ]

        self.current_q = 0
        self.score = 0

        self.ask_user_info()

    def ask_user_info(self):
        self.clear_frame()
        container = tk.Frame(self, bg="#040323")
        container.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(container, text="Ingrese su número de reloj:",
                 fg="white", bg="#040323", font=("Arial", 18)).pack(pady=10)
        self.clock_entry = tk.Entry(container, font=("Arial", 18), justify="center", width=25)
        self.clock_entry.pack(pady=5)

        tk.Label(container, text="Ingrese su nombre:",
                 fg="white", bg="#040323", font=("Arial", 18)).pack(pady=10)
        self.name_entry = tk.Entry(container, font=("Arial", 18), justify="center", width=25)
        self.name_entry.pack(pady=5)

        tk.Button(container, text="Continuar", command=self.save_user,
                  font=("Arial", 18), bg="#070543", fg="white", width=15).pack(pady=20)

    def save_user(self):
        clock_number = self.clock_entry.get().strip()
        name = self.name_entry.get().strip()

        if not clock_number or not name:
            messagebox.showwarning("Faltan datos", "Debe ingresar ambos campos.")
            return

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

        # Count previous attempts for this user
        cursor.execute("SELECT COUNT(*) FROM training_one_results WHERE user_id=?", (self.user_id,))
        self.attempts = cursor.fetchone()[0] + 1  # next attempt number

        conn.close()
        self.start_quiz()

    def start_quiz(self):
        self.clear_frame()
        q, options, _ = self.questions[self.current_q]

        # Title
        tk.Label(self, text="Entrenamiento Uno: Arnés de Cables y Electricidad",
                 fg="white", bg="#040323", font=("Arial", 24, "bold")).pack(pady=20)

        # Question number
        tk.Label(self, text=f"Pregunta {self.current_q + 1} de {len(self.questions)}",
                 fg="#CCCCCC", bg="#040323", font=("Arial", 16, "italic")).pack(pady=5)

        # Question text
        tk.Label(self, text=q, fg="white", bg="#040323",
                 font=("Arial", 20, "bold"), wraplength=900, justify="center").pack(pady=20)

        # Multiple choice buttons
        for option in options:
            tk.Button(self, text=option, font=("Arial", 18), bg="#070543", fg="white",
                      width=30, command=lambda opt=option: self.check_answer(opt)).pack(pady=10)

    def check_answer(self, selected_option):
        _, _, correct = self.questions[self.current_q]
        if selected_option.lower() == correct.lower():
            self.score += 1

        self.current_q += 1

        if self.current_q < len(self.questions):
            self.start_quiz()
        else:
            self.show_results()

    def show_results(self):
        self.clear_frame()
        tk.Label(self, text="¡Has terminado!", fg="white", bg="#040323",
                 font=("Arial", 28, "bold")).pack(pady=20)
        tk.Label(self, text=f"Tu puntaje: {self.score} / {len(self.questions)}",
                 fg="#FFD700", bg="#040323", font=("Arial", 24)).pack(pady=20)

        tk.Button(self, text="Cerrar", command=self.destroy,
                  font=("Arial", 18), bg="#070543", fg="white", width=15).pack(pady=20)

        self.save_results()

    def save_results(self):
        conn = sqlite3.connect("database/users.db")
        cursor = conn.cursor()

        # Save new record with attempts count
        cursor.execute("""
            INSERT INTO training_one_results (user_id, score, attempts, date)
            VALUES (?, ?, ?, ?)
        """, (self.user_id, self.score, self.attempts, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))

        conn.commit()
        conn.close()

    def clear_frame(self):
        for widget in self.winfo_children():
            widget.destroy()
