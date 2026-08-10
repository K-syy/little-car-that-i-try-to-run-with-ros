#!/usr/bin/env python3
"""第4章: 多机器人协同控制器 —— 机器人1领航,机器人2跟随(简化示例)"""
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist


class MultiRobotCoordinator(Node):
    def __init__(self):
        super().__init__('multi_robot_coordinator')

        self.robot1_cmd_pub = self.create_publisher(
            Twist, '/robot1/cmd_vel', 10)
        self.robot2_cmd_pub = self.create_publisher(
            Twist, '/robot2/cmd_vel', 10)

        # 每 0.1s 发布一次控制指令
        self.timer = self.create_timer(0.1, self.coordinate)
        self.get_logger().info('MultiRobotCoordinator 已启动: robot1 领航, robot2 跟随')

    def coordinate(self):
        # 简单的协同算法: 机器人1领航,机器人2跟随
        msg1 = Twist()
        msg1.linear.x = 0.2
        self.robot1_cmd_pub.publish(msg1)

        msg2 = Twist()
        msg2.linear.x = 0.2
        # 这里可以添加更复杂的协同逻辑
        self.robot2_cmd_pub.publish(msg2)


def main(args=None):
    rclpy.init(args=args)
    node = MultiRobotCoordinator()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
