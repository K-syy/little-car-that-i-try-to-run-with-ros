#!/usr/bin/env python3
"""第6章: 自主探索节点 —— 基于栅格地图的简化边界探索算法"""
import rclpy
from rclpy.node import Node
from nav_msgs.msg import OccupancyGrid
from geometry_msgs.msg import PoseArray, Pose


class ExplorationNode(Node):
    def __init__(self):
        super().__init__('exploration_node')

        self.map_sub = self.create_subscription(
            OccupancyGrid, '/map', self.map_callback, 10)
        self.goal_pub = self.create_publisher(
            PoseArray, '/exploration_goals', 10)
        self.get_logger().info('Exploration node started')

    def map_callback(self, msg):
        # 简单的边界探索算法
        goals = PoseArray()
        goals.header = msg.header

        # 分析地图数据,寻找未探索区域
        # 这里使用一个简化的示例算法
        for i in range(0, msg.info.width, 10):
            for j in range(0, msg.info.height, 10):
                index = j * msg.info.width + i
                if index < len(msg.data) and msg.data[index] == -1:  # 未探索区域
                    goal = Pose()
                    goal.position.x = i * msg.info.resolution + msg.info.origin.position.x
                    goal.position.y = j * msg.info.resolution + msg.info.origin.position.y
                    goals.poses.append(goal)

        if goals.poses:
            self.goal_pub.publish(goals)
            self.get_logger().info(f'发布 {len(goals.poses)} 个探索目标点')


def main(args=None):
    rclpy.init(args=args)
    node = ExplorationNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
