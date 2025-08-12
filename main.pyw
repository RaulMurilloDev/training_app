import sqlite3
import traceback
import tkinter as tk
from tkinter import ttk, messagebox, Menu
import sys
from modules.trainingOne import launch_training_one
from modules.records_viewer import RecordsViewer
from modules.trainingTwo import launch_training_two



def create_database():
    try:
        conn = sqlite3.connect("database/users.db")
        cursor = conn.cursor()

        # Users table
        cursor.execute('''CREATE TABLE IF NOT EXISTS users (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            clock_number TEXT NOT NULL UNIQUE,
                            name TEXT NOT NULL
                        )''')

        # Training One results table with attempts column
        cursor.execute('''CREATE TABLE IF NOT EXISTS training_one_results (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            user_id INTEGER NOT NULL,
                            score INTEGER NOT NULL,
                            attempts INTEGER DEFAULT 0,
                            date TEXT NOT NULL,
                            FOREIGN KEY (user_id) REFERENCES users(id)
                        )''')

        # Training Two results table (example structure)
        cursor.execute('''
                            CREATE TABLE IF NOT EXISTS training_two_results (
                                id INTEGER PRIMARY KEY AUTOINCREMENT,
                                user_id INTEGER NOT NULL,
                                score INTEGER NOT NULL,
                                attempts INTEGER NOT NULL,
                                date TEXT NOT NULL,
                                FOREIGN KEY (user_id) REFERENCES users(id)
                            )
                        ''')


        conn.commit()
        print('Tables created successfully')
    except Exception as e:
        print("Error creating database:", e)
    finally:
        if conn:
            conn.close()


            

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.state('zoomed')
        self.title('Centro de Entrenamiento!')
        self.minsize(800, 600)
        self.configure(background="#040323")
        self.iconbitmap('assets/icons/ICON.ico')
        self.create_menu()

        self.create_main_menu()
        self.create_buttons()
        self.create_labels()

    def create_labels(self):    
        self.title_label = tk.Label(self.main_menu, text="Centro de Entrenamiento", 
                                    bg="#100F37", fg="white", font=("Arial", 24))
        self.title_label.grid(row=0, column=0, columnspan=6,pady=10, sticky="nsew")

    def create_buttons(self):
        self.cursoUnoBtn = tk.Button(self.main_menu, bg="#070543", text="Entrenamiento Uno", 
                                      foreground='white', font=('Arial', 16), anchor='center',
                                        command=lambda: launch_training_one(self))
        self.cursoUnoBtn.bind("<Enter>", lambda e: self.cursoUnoBtn.config(bg="#100C83", font=('Arial', 16)))
        self.cursoUnoBtn.bind("<Leave>", lambda e: self.cursoUnoBtn.config(bg="#070543", font=('Arial', 16)))
        self.cursoUnoBtn.grid(row=4, column=1, sticky="nsew")

        self.cursoDosBtn = tk.Button(self.main_menu, bg="#070543", text="Entrenamiento Dos", 
                                      foreground='white', font=('Arial', 16), anchor='center',
                                      command=lambda:launch_training_two(self))
        self.cursoDosBtn.bind("<Enter>", lambda e: self.cursoDosBtn.config(bg="#100C83", font=('Arial', 16)))
        self.cursoDosBtn.bind("<Leave>", lambda e: self.cursoDosBtn.config(bg="#070543", font=('Arial', 16)))
        self.cursoDosBtn.grid(row=4, column=5, sticky="nsew")

        self.cursoTresBtn = tk.Button(self.main_menu, bg="#070543", text="Entrenamiento Tres *", 
                                      foreground='white', font=('Arial', 16), anchor='center',
                                      command=lambda:messagebox.showinfo('TESTER', 'Por implementar'))
        self.cursoTresBtn.bind("<Enter>", lambda e: self.cursoTresBtn.config(bg="#100C83", font=('Arial', 16)))
        self.cursoTresBtn.bind("<Leave>", lambda e: self.cursoTresBtn.config(bg="#070543", font=('Arial', 16)))
        self.cursoTresBtn.grid(row=4, column=8, sticky="nsew")

        self.cursoCuatroBtn = tk.Button(self.main_menu, bg="#070543", text="Entrenamiento Cuatro *", 
                                      foreground='white', font=('Arial', 16), anchor='center',
                                      command=lambda:messagebox.showinfo('TESTER', 'Por implementar'))
        self.cursoCuatroBtn.bind("<Enter>", lambda e: self.cursoCuatroBtn.config(bg="#100C83", font=('Arial', 16)))
        self.cursoCuatroBtn.bind("<Leave>", lambda e: self.cursoCuatroBtn.config(bg="#070543", font=('Arial', 16)))
        self.cursoCuatroBtn.grid(row=4, column=11, sticky="nsew")

        self.cursoCincoBtn = tk.Button(self.main_menu, bg="#070543", text="Entrenamiento Cinco *", 
                                      foreground='white', font=('Arial', 16), anchor='center',
                                      command=lambda:messagebox.showinfo('TESTER', 'Por implementar'))
        self.cursoCincoBtn.bind("<Enter>", lambda e: self.cursoCincoBtn.config(bg="#100C83", font=('Arial', 16)))
        self.cursoCincoBtn.bind("<Leave>", lambda e: self.cursoCincoBtn.config(bg="#070543", font=('Arial', 16)))
        self.cursoCincoBtn.grid(row=4, column=11, sticky="nsew")


        self.records = tk.Button(self.main_menu, bg="#070543", text="Records!", 
                                      foreground='white', font=('Arial', 16), anchor='center',
                                      command=lambda: RecordsViewer(self))
        self.records.bind("<Enter>", lambda e: self.records.config(bg="#100C83", font=('Arial', 16)))
        self.records.bind("<Leave>", lambda e: self.records.config(bg="#070543", font=('Arial', 16)))
        self.records.grid(row=16, column=1, sticky="nsew")
    

    def create_menu(self):
        self.main_menu = Menu(self)
        self.submenu = Menu(self.main_menu, tearoff=0)
        self.submenu.add_command(label='Cerrar App', command=lambda:sys.exit())
        self.main_menu.add_cascade(label='Opciones', menu=self.submenu)
        self.configure(menu=self.main_menu)

    def create_main_menu(self):
        self.main_menu = tk.Frame(self, bg="#040323")
        for i in range(20):
            self.main_menu.grid_columnconfigure(i, weight=1)
            self.main_menu.grid_rowconfigure(i, weight=1)
        return self.main_menu.place(relx=0, rely=0, relwidth=1, relheight=1)

def main():
    create_database()
    app = App()

    def on_closing():
        app.destroy()
        app.quit()

    app.protocol("WM_DELETE_WINDOW", on_closing)
    app.mainloop()

if __name__ == "__main__":
    main()