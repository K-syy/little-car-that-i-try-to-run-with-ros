#!/usr/bin/env python3
"""临时 joint_state 发布器:提供轮子关节位置(0),使 robot_state_publisher 能发布 TF。

用途:绕过 gz_ros2_control 环境 bug(controller_manager 崩溃导致 joint_states 缺失),
让 RViz 能显示完整机器人模型。仅用于可视化,不驱动物理。
"""
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState


class JointStatePublisherNode(Node):
    def __init__(self):
        super().__init__('joint_state_publisher_node')
        self.pub = self.create_publisher(JointState, '/joint_states', 10)
        self.timer = self.create_timer(0.1, self.publish_joint_states)
        self.get_logger().info('JointStatePublisherNode 已启动(发布 0 位置轮子关节)')

    def publish_joint_states(self):
        msg = JointState()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.name = ['left_wheel_joint', 'right_wheel_joint']
        msg.position = [0.0, 0.0]
        msg.velocity = [0.0, 0.0]
        msg.effort = [0.0, 0.0]
        self.pub.publish(msg)


def main(args=None):
    rclpy.init(args=args)
    node = JointStatePublisherNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
