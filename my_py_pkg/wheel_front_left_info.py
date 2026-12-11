#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import Int32


class WheelFrontLeftInfoNode(Node):
    def __init__(self):
        super().__init__("wheel_front_left_info")
        self.latest_speed = 0
        self.latest_angle = 0

        self.create_subscription(
            Int32, "/wheel_front_left_speed", self.speed_callback, 10
        )
        self.create_subscription(
            Int32, "/wheel_front_left_angle", self.angle_callback, 10
        )

    def speed_callback(self, msg: Int32):
        self.latest_speed = msg.data
        self.get_logger().info(
            f"Speed: {self.latest_speed} | Angle: {self.latest_angle}"
        )

    def angle_callback(self, msg: Int32):
        self.latest_angle = msg.data
        self.get_logger().info(
            f"Speed: {self.latest_speed} | Angle: {self.latest_angle}"
        )


def main(args=None):
    rclpy.init(args=args)
    node = WheelFrontLeftInfoNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()