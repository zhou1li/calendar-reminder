#!/usr/bin/env python3
import tkinter as tk
import tkcalendar

root = tk.Tk()
root.withdraw()

cal = tkcalendar.Calendar(root)

print("Calendar对象方法:")
for attr in dir(cal):
    if not attr.startswith('_') or 'month' in attr.lower():
        print(f"  {attr}")

print("\n搜索'month'相关方法:")
for attr in dir(cal):
    if 'month' in attr.lower():
        print(f"  {attr}")

root.destroy()