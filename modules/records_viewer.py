import tkinter as tk
from tkinter import messagebox
import sqlite3
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
import numpy as np

class RecordsViewer(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title("Records Visualization")
        self.geometry("900x600")
        self.configure(bg="#040323")
        self.state('zoomed')

        # Fetch data
        self.data = self.fetch_data()
        if not self.data:
            messagebox.showinfo("No data", "No records found to display.")
            self.destroy()
            return

        self.create_plot()

    def fetch_data(self):
        conn = sqlite3.connect("database/users.db")
        cursor = conn.cursor()

        # Query highest scores per user per training
        cursor.execute("""
            SELECT u.clock_number, u.name, 
                   MAX(t1.score) as training_one_highscore,
                   IFNULL(MAX(t2.score), 0) as training_two_highscore
            FROM users u
            LEFT JOIN training_one_results t1 ON u.id = t1.user_id
            LEFT JOIN training_two_results t2 ON u.id = t2.user_id
            GROUP BY u.id
            ORDER BY u.clock_number
        """)
        rows = cursor.fetchall()
        conn.close()
        return rows

    def create_plot(self):
        users = [f"{row[0]} ({row[1]})" for row in self.data]
        training_one_scores = [row[2] if row[2] is not None else 0 for row in self.data]
        training_two_scores = [row[3] if row[3] is not None else 0 for row in self.data]

        x = np.arange(len(users))
        width = 0.35

        fig, ax = plt.subplots(figsize=(10,6))
        fig.patch.set_facecolor('#040323')
        ax.set_facecolor('#040323')

        bars1 = ax.bar(x - width/2, training_one_scores, width, label='Entrenamiento 1', color='#1f77b4')
        bars2 = ax.bar(x + width/2, training_two_scores, width, label='Entrenamiento 2', color='#ff7f0e')

        ax.set_ylabel('Puntaje Máximo', color='white', fontsize=14)
        ax.set_title('Puntajes Máximos por Usuario y Entrenamiento', color='white', fontsize=16)
        ax.set_xticks(x)
        ax.set_xticklabels(users, rotation=45, ha='right', fontsize=10)
        ax.legend(facecolor='#040323', edgecolor='white', labelcolor='white')
        ax.tick_params(colors='white')

        # Adjust layout to prevent clipping labels
        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=self)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
