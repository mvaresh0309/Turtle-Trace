#! /usr/bin/env python3

from tkinter import *
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped


class GUI_PUBLISHER(Node):
    def __init__(self):
        super().__init__('GUI_PUBLISHER')
        # Creating the ROS2 Publisher
        self.gui_pub = self.create_publisher(PoseStamped, 'gui_publisher', 100)


def main():
    rclpy.init()
    publisher_obj = GUI_PUBLISHER()

    app = Tk()
    app.geometry("500x540")  # 500x500 is the default pixel window of turtlesim in ROS2
    # I added some more pixels in y direction to add buttons
    app.title("Turtlesim Path Drawer")

    drawing_enabled = True
    last_x, last_y = 0, 0

    def toggle_draw():
        nonlocal drawing_enabled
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
        nonlocal last_x, last_y
        last_x = event.x
        last_y = event.y
        publish_position(event.x, event.y, 0)

    def publish_position(px, py, k):
        msg = PoseStamped()
        msg.header.stamp = publisher_obj.get_clock().now().to_msg()
        if k == 0:
            msg.header.frame_id = 'new_stroke'
        elif k == 1:
            msg.header.frame_id = 'draw'

        # Converting the 500x500 pixels to -11.09 to 11.09 Turtlesim coordinates
        px = max(0.0, min(500, float(px)))
        py = max(0.0, min(500.0, float(py)))

        msg.pose.position.x = (float(px) / 500.0) * 11.09
        msg.pose.position.y = ((500 - float(py)) / 500.0) * 11.09
        msg.pose.orientation.w = 1.0
        publisher_obj.gui_pub.publish(msg)

    def draw_diagram(event):
        if not drawing_enabled:
            return
        nonlocal last_x, last_y

        if abs(last_x - event.x) < 5 and abs(last_y - event.y) < 5:
            return
        canvas.create_line((last_x, last_y, event.x, event.y), fill='white', width=3)
        last_x = event.x
        last_y = event.y
        publish_position(event.x, event.y, 1)  # Dragging also publishes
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

    try:
        app.mainloop()
    finally:
        publisher_obj.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
