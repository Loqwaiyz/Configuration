import tkinter as tk #GUI
from tkinter import ttk #виджеты
from tkinter import scrolledtext #полоска-слайдер

window = tk.Tk() #создание окна
window.geometry("1000x540")
window.title("Terminal Emulator")

top_frame = tk.Frame(window) #создали фрейм (массив?), куда засунули пользователя, поле ввода и кнопку
top_frame.pack(fill="x", padx = 5, pady = 5)

user = tk.Label(top_frame, text="Mikhail@hostname:~$",font=("Courier", 12)) #имя пользователя
user.grid(row=0, column=0, sticky="w")

entry = tk.Entry(top_frame, width = 50) #поле ввода
entry.grid(row = 0, column= 1, sticky = "ew", padx=5)

enter_btn = tk.Button(top_frame, text="Enter") #кнопка ввод
enter_btn.grid(row=0, column = 2, padx=5)

arrow_undr_enter = tk.Label(top_frame, text = "^^") #хаха шутка смешнявка ч1
arrow_undr_enter.grid(row = 1, column = 2)

btn_undr_arr = tk.Label(top_frame, text = "пока декор") #хаха шутка смешнявка ч2
btn_undr_arr.grid(row = 3, column = 2)

label = tk.Label(window, text="Тестовый текст") #тестовый текст
label.pack(pady=20)

top_frame.grid_columnconfigure(1, weight=1) #конфиг, чтобы строка терминала была динамической (менялась от размера окна)

window.mainloop()

