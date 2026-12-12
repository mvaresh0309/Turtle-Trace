#! /usr/bin/env python3

import rclpy
import math
from rclpy.node import Node
from rclpy.time import Time

from geometry_msgs.msg import Twist
from turtlesim.msg import Pose
from geometry_msgs.msg import PoseStamped
from turtlesim.srv import SetPen, TeleportAbsolute

from collections import deque

topic_listen1 = 'gui_publisher'
topic_listen2 = '/turtle1/pose'
topic_publish = '/turtle1/cmd_vel'


class TURTLE_PUBLISHER(Node):
    def __init__(self):
        super().__init__('TURTLE_PUBLISHER')

        self.sub1 = self.create_subscription(PoseStamped, topic_listen1, self.receive_callback, 100)

        self.sub2 = self.create_subscription(Pose, topic_listen2, self.pose_callback, 10)

        self.pub = self.create_publisher(Twist, topic_publish, 10)

        # Code to spawn the turtle at our required position initially
        self.pen_client = self.create_client(SetPen, '/turtle1/set_pen')
        self.teleport_client = self.create_client(TeleportAbsolute, '/turtle1/teleport_absolute')
        self.pen_client.wait_for_service()
        self.teleport_client.wait_for_service()

        # Trying out a FIFO based logic
        self.points = deque()
        self.initial_pose = None
        self.current_pose = None
        self.ready_to_draw = False

    def receive_callback(self, msg):
        if self.initial_pose is None:
            self.initial_pose = msg
            self.teleport_without_drawing(msg)

        else:
            self.points.append(msg)

    def teleport_without_drawing(self, msg):

        # Pause the control loop and stop turtle while teleporting!
        self.ready_to_draw = False
        self.pub.publish(Twist())

        x = msg.pose.position.x
        y = msg.pose.position.y
        q = msg.pose.orientation
        theta = math.atan2(2.0 * (q.w * q.z), 1.0 - 2.0 * (q.z * q.z))

        # Lift the pen
        pen_future = self.pen_client.call_async(SetPen.Request(r=255, g=255, b=255, width=3, off=1))
        pen_future.add_done_callback(lambda f: self.do_teleport(x, y, theta))

    def do_teleport(self, x, y, theta):
        # teleport once the pen is lifted up for sure
        teleport_future = self.teleport_client.call_async(
            TeleportAbsolute.Request(x=x, y=y, theta=theta))
        teleport_future.add_done_callback(self.enable_pen_callback)

    def enable_pen_callback(self, future):
        pen_future = self.pen_client.call_async(SetPen.Request(r=255, g=255, b=255, width=3, off=0))
        pen_future.add_done_callback(self.resume_drawing_callback)

    def resume_drawing_callback(self, future):
        self.ready_to_draw = True

    def pose_callback(self, msg):
        self.current_pose = msg

        # Run continously at 62Hz as soon as position update arrives
        if self.ready_to_draw:
            self.control_loop()

    def control_loop(self):
        # pose_target is of PoseStamped Type, current_pose is of Pose type
        # controlVel is of Twist type
        controlVel = Twist()

        # Stop if all queued points are done scenes
        if not self.points or self.current_pose is None:
            self.pub.publish(controlVel)
            return

        # Start of a new stroke must immediately trigger teleport!
        if self.points[0].header.frame_id == 'new_stroke':
            next_stroke_msg = self.points.popleft()
            self.teleport_without_drawing(next_stroke_msg)
            return
        target = self.points[0].pose
        distance = math.hypot(
            target.position.x - self.current_pose.x,
            target.position.y - self.current_pose.y
        )

        # If close enough, pop that point and move onto next
        if distance < 0.08:
            self.points.popleft()
            return
        angle_to_target = math.atan2(
            target.position.y - self.current_pose.y,
            target.position.x - self.current_pose.x
        )
        yaw_diff = angle_to_target - self.current_pose.theta
        yaw_diff = math.atan2(math.sin(yaw_diff), math.cos(yaw_diff))

        # Turn first until properly aligned, then drive FORWARD in that heading directin
        if abs(yaw_diff) > 0.1:
            controlVel.angular.z = max(-4.0, min(4.0, 4.0 * yaw_diff))  # Proportional to Error!!
        else:
            controlVel.angular.z = 2.0 * yaw_diff  # Minor steering corrections..might remove
            controlVel.linear.x = max(0.5, min(3.0, 3.0 * distance))
        self.pub.publish(controlVel)


def main(args=None):
    rclpy.init(args=args)
    turtle_pub = TURTLE_PUBLISHER()

    rclpy.spin(turtle_pub)

    turtle_pub.destroy_node()

    rclpy.shutdown()


if __name__ == '__main__':
    main()
