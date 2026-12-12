#! /usr/bin/env python3

import rclpy
import math
from rclpy.node import Node
from rclpy.time import Time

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

prev_time = None
current_time = None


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
        global pose_target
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
        else:
            pose_target = msg
            self.control_loop(pose_target, current_pose)

    def enable_pen_callback(self, future):
        self.pen_client.call_async(SetPen.Request(r=255, g=255, b=255, width=3, off=0))

    def pose_callback(self, msg):
        global current_pose
        current_pose = msg

    def control_loop(self, pose_target, current_pose):
        # pose_target is of PoseStamped Type, current_pose is of Pose type
        # controlVel is of Twist type
        global prev_time
        global current_time
        global delta
        current_time = Time.from_msg(pose_target.header.stamp)

        target = pose_target.pose
        distance = math.hypot(
            target.position.x - current_pose.x,
            target.position.y - current_pose.y
        )
        angle_to_target = math.atan2(
            target.position.y - current_pose.y,
            target.position.x - current_pose.x
        )
        yaw_diff = angle_to_target - current_pose.theta
        yaw_diff = math.atan2(math.sin(yaw_diff), math.cos(yaw_diff))

        if prev_time is not None:
            duration = current_time - prev_time
            delta = duration.nanoseconds / 1e9
        else:
            prev_time = current_time
            return
        prev_time = current_time
        if abs(yaw_diff) > 0.05:
            if yaw_diff < 0:
                controlVel.linear.x = 0.0
                controlVel.linear.y = 0.0
                controlVel.angular.z = -1.0
            else:
                controlVel.linear.x = 0.0
                controlVel.linear.y = 0.0
                controlVel.angular.z = 1.0
        else:
            controlVel.angular.z = 0.0
            speed = 1.0
            if abs(distance) < 0.05:
                controlVel.linear.x = 0.0
                controlVel.linear.y = 0.0
            else:
                controlVel.linear.x = speed
                controlVel.linear.y = 0.0
        self.pub.publish(controlVel)


def main(args=None):
    rclpy.init(args=args)
    turtle_pub = TURTLE_PUBLISHER()

    rclpy.spin(turtle_pub)

    turtle_pub.destroy_node()

    rclpy.shutdown()


if __name__ == '__main__':
    main()
