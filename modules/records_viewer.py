import tkinter as tk
import sqlite3
from datetime import datetime

class RecordsViewer(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title("Resumen de Resultados")
        self.geometry("1000x600")
        self.configure(background="#040323")
        self.iconbitmap('assets/icons/ICON.ico')
        self.state('zoomed')

        self.show_records()

    def show_records(self):
        conn = sqlite3.connect("database/users.db")
        cursor = conn.cursor()

        # Query to get all users with their training_one and training_two results
        cursor.execute("""
            SELECT 
                u.clock_number, u.name,
                IFNULL(t1.score, 'No data') as training_one_score,
                IFNULL(t1.date, '') as training_one_date,
                IFNULL(t2.attempts, 'No data') as training_two_attempts,
                IFNULL(t2.correct_count, 'No data') as training_two_correct,
                IFNULL(t2.date, '') as training_two_date
            FROM users u
            LEFT JOIN (
                SELECT user_id, MAX(score) as score, MAX(date) as date
                FROM training_one_results
                GROUP BY user_id
            ) t1 ON u.id = t1.user_id
            LEFT JOIN training_two_results t2 ON u.id = t2.user_id
            ORDER BY u.clock_number
        """)
        rows = cursor.fetchall()
        conn.close()

        if not rows:
            tk.Label(self, text="No hay registros para mostrar", fg="white", bg="#040323", font=("Arial", 20)).pack(pady=20)
            return

        # Create headers
        headers = ["Número de Reloj", "Nombre", "Entrenamiento Uno (Puntaje)", "Fecha", 
                   "Entrenamiento Dos (Intentos)", "Correctas", "Fecha"]
        for col, header in enumerate(headers):
            lbl = tk.Label(self, text=header, fg="white", bg="#100C83", font=("Arial", 14, "bold"), borderwidth=2, relief="groove")
            lbl.grid(row=0, column=col, sticky="nsew", padx=1, pady=1)

        # Fill data rows
        for row_idx, row in enumerate(rows, start=1):
            for col_idx, val in enumerate(row):
                # Format dates nicely or empty string
                if col_idx in [3, 6]:  # date columns
                    if val:
                        try:
                            dt = datetime.strptime(val, "%Y-%m-%d %H:%M:%S")
                            val = dt.strftime("%d-%m-%Y %H:%M")
                        except Exception:
                            pass
                    else:
                        val = "-"
                lbl = tk.Label(self, text=val, fg="white", bg="#040323", font=("Arial", 12), borderwidth=1, relief="solid")
                lbl.grid(row=row_idx, column=col_idx, sticky="nsew", padx=1, pady=1)

        # Configure grid columns to expand evenly
        for col in range(len(headers)):
            self.grid_columnconfigure(col, weight=1)
