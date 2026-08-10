# 第7章: 调试与性能优化

## 日志记录
ROS 2 节点内日志级别:
- `self.get_logger().debug('Detailed debug info')`
- `self.get_logger().info('General information')`
- `self.get_logger().warn('Warning message')`
- `self.get_logger().error('Error message')`

启动节点时指定日志级别:
```bash
ros2 run mbot_gazebo exploration_node --ros-args --log-level debug
```

## rqt 工具
```bash
sudo apt install ros-jazzy-rqt*
ros2 run rqt_graph rqt_graph   # 查看节点关系
ros2 run rqt_plot rqt_plot     # 绘制数据曲线
```

## Gazebo 性能监控
```bash
gz stats -p   # 实时帧率、物理更新速率、实时因子
```

## 性能优化建议
- 降低渲染质量: Gazebo 界面按 Esc -> Visualization -> 降低纹理质量/阴影
- 简化碰撞模型: URDF 用简单几何体作 collision
- 调整物理参数: 降低物理更新精度和频率
- LOD: 为复杂模型创建多个细节级别

## QoS 策略(ROS 2 DDS)
```python
from rclpy.qos import QoSProfile, QoSHistoryPolicy, QoSDurabilityPolicy
qos = QoSProfile(
    depth=10,
    history=QoSHistoryPolicy.KEEP_LAST,
    durability=QoSDurabilityPolicy.VOLATILE,
)
```

## ros2 bag 记录与回放
```bash
# 记录数据
ros2 bag record -o my_bag /scan /camera/image_raw /cmd_vel
# 回放数据
ros2 bag play my_bag
```
