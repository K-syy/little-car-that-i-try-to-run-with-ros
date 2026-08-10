#!/usr/bin/env python3
"""第6章: 数字孪生系统 —— 将真实机器人位姿映射到仿真环境(简化同步)"""
import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
from geometry_msgs.msg import Twist


class DigitalTwinNode(Node):
    def __init__(self):
        super().__init__('digital_twin_node')

        # 订阅真实机器人的话题
        self.real_pose_sub = self.create_subscription(
            Odometry, '/real_robot/odom', self.real_pose_callback, 10)

        # 发布到仿真机器人
        self.sim_cmd_pub = self.create_publisher(
            Twist, '/sim_robot/cmd_vel', 10)

        self.get_logger().info('DigitalTwinNode 已启动')

    def real_pose_callback(self, msg):
        # 将真实机器人的位姿同步到仿真环境
        # 这里可以添加一些预测或补偿算法
        # 简化的同步: 基于位姿误差计算控制量
        cmd = Twist()
        # 示例: 简单比例控制(位姿误差 -> 速度)
        cmd.linear.x = 0.5 * msg.twist.twist.linear.x
        cmd.angular.z = 0.5 * msg.twist.twist.angular.z
        self.sim_cmd_pub.publish(cmd)


def main(args=None):
    rclpy.init(args=args)
    node = DigitalTwinNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
