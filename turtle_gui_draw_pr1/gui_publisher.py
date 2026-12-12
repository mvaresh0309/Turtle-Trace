# Let me try using Tkinter first as that is something I have already worked with for board project
from tkinter import *

app = Tk()
app.geometry("500x540")  # 500x500 is the default pixel window of turtlesim in ROS2
# I added some more pixels in y direction to add buttons
app.title("Turtlesim Path Drawer")

drawing_enabled = True
last_x, last_y = 0, 0


def toggle_draw():
    global drawing_enabled
    drawing_enabled = not drawing_enabled
    if drawing_enabled:
        draw_btn.config(text="Draw: ON", bg="#2e7d32")
    else:
        draw_btn.config(text="Draw: OFF", bg="#555555")


def clear_canvas():
    canvas.delete("all")  # Removes all drawn lines from the canvas.


def get_x_and_y(event):
    if not drawing_enabled:
        return
    global last_x, last_y
    last_x = event.x
    last_y = event.y


def draw_diagram(event):
    if not drawing_enabled:
        return
    global last_x, last_y
    canvas.create_line((last_x, last_y, event.x, event.y), fill='white', width=3)
    last_x = event.x
    last_y = event.y


# Button Bar at the top
toolbar = Frame(app, bg="#1e1e1e", height=40)
toolbar.pack(side="top", fill="x")

draw_btn = Button(
    toolbar,
    text="Draw: ON",
    command=toggle_draw,
    bg="#2e7d32",
    fg="white",
    font=("Arial", 10, "bold"),
    bd=0,
    padx=12,
    pady=4,
    cursor="hand2"
)


draw_btn.pack(side="left", padx=10, pady=6)

clear_btn = Button(
    toolbar,
    text="Clear",
    command=clear_canvas,
    bg="#c62828",
    fg="white",
    font=("Arial", 10, "bold"),
    bd=0,
    padx=12,
    pady=4,
    cursor="hand2"
)
clear_btn.pack(side="left", padx=5, pady=6)


canvas = Canvas(app, bg='royal blue', width=500, height=500, highlightthickness=0)
canvas.pack(side="bottom", fill="both", expand=1)

canvas.bind("<Button-1>", get_x_and_y)  # The Button of our mouse

canvas.bind("<B1-Motion>", draw_diagram)

app.mainloop()
