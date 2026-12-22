
import tkinter as tk
from tkinter import messagebox

def calculate_bmi():
    try:
        weight = float(weight_entry.get())
        height = float(height_entry.get())

        if weight <= 0 or height <= 0:
            messagebox.showerror( "Enter valid weight and height")
            return

        height = height / 100
        bmi = weight / (height * height)

        bmi_label.config(text=f"Your BMI: {bmi:.2f}")

        if bmi < 18.5:
            result_label.config(text="You are Underweight", fg="orange")
        elif bmi < 25:
            result_label.config(text="You are Normal", fg="green")
        elif bmi < 30:
            result_label.config(text="You are Overweight", fg="orange")
        else:
            result_label.config(text="You are Obese", fg="red")

    except ValueError:
        messagebox.showerror( "Please enter valid numbers")


root = tk.Tk()
root.title("BMI Calculator")
root.geometry("400x450")
root.config(bg="#202A44")
root.resizable(False, False)

title = tk.Label(
    root,
    text="BMI CALCULATOR",
    font=("Arial", 22, "bold"),
    bg="#202A44",
    fg="white"
)
title.pack(pady=25)

tk.Label(
    root,
    text="Enter Weight (kg)",
    font=("Arial", 12),
    bg="#202A44",
    fg="white"
).pack(pady=5)

weight_entry = tk.Entry(root, font=("Arial", 14), justify="center")
weight_entry.pack(pady=5)

tk.Label(
    root,
    text="Enter Height (cm)",
    font=("Arial", 12),
    bg="#202A44",
    fg="white"
).pack(pady=5)

height_entry = tk.Entry(root, font=("Arial", 14), justify="center")
height_entry.pack(pady=5)

calculate_button = tk.Button(
    root,
    text="Calculate BMI",
    font=("Arial", 12, "bold"),
    bg="#00B894",
    fg="white",
    command=calculate_bmi
)
calculate_button.pack(pady=25)

bmi_label = tk.Label(
    root,
    text="Your BMI: --",
    font=("Arial", 16, "bold"),
    bg="#202A44",
    fg="white"
)
bmi_label.pack(pady=10)

result_label = tk.Label(
    root,
    text="Enter your details",
    font=("Arial", 14, "bold"),
    bg="#202A44",
    fg="white"
)
result_label.pack(pady=10)

root.mainloop()
