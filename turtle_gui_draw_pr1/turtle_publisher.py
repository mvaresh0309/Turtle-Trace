#! /usr/bin/env python3

import rclpy
import math
from rclpy.node import Node

from geometry_msgs.msg import Twist
from turtlesim.msg import Pose
from geometry_msgs.msg import PoseStamped
from turtlesim.srv import SetPen, TeleportAbsolute

topic_listen1 = 'gui_publisher'
topic_listen2 = '/turtle1/pose'
topic_publish = '/turtle1/cmd_vel'


pose_target = None
initial_pose = None
current_pose = None
controlVel = Twist()


class TURTLE_PUBLISHER(Node):
    def __init__(self):
        super().__init__('TURTLE_PUBLISHER')

        self.sub1 = self.create_subscription(PoseStamped, topic_listen1, self.receive_callback, 10)

        self.sub2 = self.create_subscription(Pose, topic_listen2, self.pose_callback, 10)

        self.pub = self.create_publisher(Twist, topic_publish, 10)

        # Code to spawn the turtle at our required position initially
        self.pen_client = self.create_client(SetPen, '/turtle1/set_pen')
        self.teleport_client = self.create_client(TeleportAbsolute, '/turtle1/teleport_absolute')
        self.pen_client.wait_for_service()
        self.teleport_client.wait_for_service()

    def receive_callback(self, msg):
        global initial_pose
        if initial_pose is None:
            initial_pose = msg
            x = msg.pose.position.x
            y = msg.pose.position.y
            q = msg.pose.orientation
            theta = math.atan2(2.0 * (q.w * q.z), 1.0 - 2.0 * (q.z * q.z))

            self.pen_client.call_async(SetPen.Request(r=255, g=255, b=255, width=3, off=1))
            teleport_future = self.teleport_client.call_async(
                TeleportAbsolute.Request(x=x, y=y, theta=theta))
            teleport_future.add_done_callback(self.enable_pen_callback)

    def enable_pen_callback(self, future):
        self.pen_client.call_async(SetPen.Request(r=255, g=255, b=255, width=3, off=0))

    def pose_callback(self, msg):
        pass


def main(args=None):
    rclpy.init(args=args)
    turtle_pub = TURTLE_PUBLISHER()

    rclpy.spin(turtle_pub)

    turtle_pub.destroy_node()

    rclpy.shutdown()


if __name__ == '__main__':
    main()
