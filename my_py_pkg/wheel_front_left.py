#!/usr/bin/env python3
import sys
import termios
import tty
import threading

import rclpy
from rclpy.node import Node
from std_msgs.msg import Int32


class WheelFrontLeftNode(Node):
    def __init__(self):
        super().__init__("wheel_front_left")
        self.speed = 0
        self.angle = 0

        self.speed_min = -32
        self.speed_max = 64
        self.angle_min = -90
        self.angle_max = 90

        # Publisher'lar
        self.speed_pub = self.create_publisher(Int32, "/wheel_front_left_speed", 10)
        self.angle_pub = self.create_publisher(Int32, "/wheel_front_left_angle", 10)

        # Başlangıç değerlerini bir kez yayınla
        self.publish_values()
        self.get_logger().info(
            "Kontroller: [w/s] Hız (+4/-4, aralık: -32..64) | "
            "[a/d] Açı (+5/-5, aralık: -90..90) | [q] Çıkış"
        )

        # Klavyeyi ayrı bir thread'de dinle
        self._running = True
        self._key_thread = threading.Thread(target=self._listen_keys, daemon=True)
        self._key_thread.start()

    def publish_values(self):
        speed_msg = Int32()
        speed_msg.data = int(self.speed)
        self.speed_pub.publish(speed_msg)

        angle_msg = Int32()
        angle_msg.data = int(self.angle)
        self.angle_pub.publish(angle_msg)

    def _get_char(self):
        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        try:
            tty.setraw(fd)
            ch = sys.stdin.read(1)
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
        return ch

    def _listen_keys(self):
        while self._running and rclpy.ok():
            try:
                key = self._get_char().lower()
            except Exception:
                break

            changed = False
            if key == "w":
                self.speed = min(self.speed_max, self.speed + 4)
                changed = True
            elif key == "s":
                self.speed = max(self.speed_min, self.speed - 4)
                changed = True
            elif key == "a":
                self.angle = min(self.angle_max, self.angle + 5)
                changed = True
            elif key == "d":
                self.angle = max(self.angle_min, self.angle - 5)
                changed = True
            elif key == "q":
                self._running = False
                rclpy.shutdown()
                break

            if changed:
                self.publish_values()

    def destroy_node(self):
        self._running = False
        super().destroy_node()


def main(args=None):
    rclpy.init(args=args)
    node = WheelFrontLeftNode()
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