#!/usr/bin/env python3
"""第7章: QoS 策略示例 —— 自定义 QoS 配置的订阅/发布"""
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, QoSHistoryPolicy, QoSDurabilityPolicy, QoSReliabilityPolicy
from std_msgs.msg import String


class QoSExample(Node):
    def __init__(self):
        super().__init__('qos_example')

        # 第7章: 自定义 QoS 策略
        qos = QoSProfile(
            depth=10,
            history=QoSHistoryPolicy.KEEP_LAST,
            durability=QoSDurabilityPolicy.VOLATILE,
            reliability=QoSReliabilityPolicy.RELIABLE,
        )

        self.pub = self.create_publisher(String, '/qos_example', qos)
        self.sub = self.create_subscription(String, '/qos_example', self.callback, qos)
        self.timer = self.create_timer(1.0, self.timer_callback)
        self.get_logger().info('QoSExample 已启动(QoS: depth=10, KEEP_LAST, VOLATILE, RELIABLE)')

    def timer_callback(self):
        msg = String()
        msg.data = 'hello with custom QoS'
        self.pub.publish(msg)

    def callback(self, msg):
        self.get_logger().info(f'收到: {msg.data}')


def main(args=None):
    rclpy.init(args=args)
    node = QoSExample()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
