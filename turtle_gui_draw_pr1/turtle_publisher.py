#! /usr/bin/env python3

import rclpy
from rclpy.node import Node

from geometry_msgs.msg import Twist
from turtlesim.msg import Pose
from geometry_msgs.msg import PoseStamped

topic_listen1 = 'gui_publisher'
topic_listen2 = '/turtle1/pose'
topic_publish = '/turtle1/cmd_vel'


class TURTLE_PUBLISHER(Node):
    def __init__(self):
        super().__init__('TURTLE_PUBLISHER')

        self.sub1 = self.create_subscription(PoseStamped, topic_listen1, self.receive_callback, 10)

        # self.sub2 = self.create_subscription(Pose, topic_listen2, self.pose_callback, 10)

    def receive_callback(self, msg):
        self.get_logger().info(f"Heard: {msg.pose.position.x:.2f},{msg.pose.position.y:.2f}")

    # def pose_callback(self, msg):
    #     self.get_logger().info(f"TurtleX:{msg.x},TurtleY:{msg.y}")


def main(args=None):
    rclpy.init(args=args)
    turtle_pub = TURTLE_PUBLISHER()

    rclpy.spin(turtle_pub)

    turtle_pub.destroy_node()

    rclpy.shutdown()


if __name__ == '__main__':
    main()
