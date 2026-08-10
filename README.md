# little-car-that-i-try-to-run-with-ros

like the name —— 基于 icode.best 教程《ros 2 jazzy与gazebo harmonic仿真实战:从零搭建机器人仿真环境与高级应用》搭建的
ROS2 Jazzy + Gazebo Harmonic 差速小车(mbot)仿真项目。

教程原文: https://icode.best/i/772086423602949 (HTML 存档见仓库根目录)

## 环境要求
- Ubuntu 24.04
- ROS2 Jazzy
- Gazebo Harmonic (Gazebo Sim 8.x)
- 依赖: `ros-jazzy-ros2-controllers`、`ros-jazzy-gz-ros2-control`、`ros-jazzy-ros2doctor`

## 项目结构
```
mbot_gazebo/
├── urdf/mbot.xacro           # 差速机器人模型(底盘+双轮+激光雷达+相机,支持命名空间)
├── config/
│   ├── controllers.yaml      # ros2_control 控制器(速度/差速驱动)
│   ├── bridge.yaml           # Gazebo <-> ROS2 话题桥接
│   └── mbot.rviz             # RViz2 可视化配置
├── launch/
│   ├── load_urdf_into_gazebo.launch.py  # 单机器人启动(第2-3章)
│   ├── multi_robot.launch.py            # 双机器人协同(第4章)
│   └── gpu_accelerated.launch.py        # GPU 加速启动(第5章)
├── worlds/mbot_gpu.sdf       # GPU 物理 world(第5章)
├── mbot_gazebo/
│   ├── multi_robot_coordinator.py  # 多机器人协同控制器(第4章)
│   ├── exploration_node.py         # 自主探索节点(第6章)
│   ├── digital_twin_node.py        # 数字孪生节点(第6章)
│   └── qos_example.py              # QoS 示例(第7章)
└── docs/ch7_debug_perf.md    # 调试与性能优化文档(第7章)
```

## 构建
```bash
cd ~/huayan
source /opt/ros/jazzy/setup.bash
colcon build --packages-select mbot_gazebo
source install/setup.bash
```

## 运行
```bash
# 单机器人 + 传感器 + RViz2(第2-3章)
ros2 launch mbot_gazebo load_urdf_into_gazebo.launch.py

# 双机器人协同(第4章)
ros2 launch mbot_gazebo multi_robot.launch.py
ros2 run mbot_gazebo multi_robot_coordinator

# GPU 加速(第5章,需 NVIDIA 驱动 + ogre2)
ros2 launch mbot_gazebo gpu_accelerated.launch.py

# 高级应用节点(第6章)
ros2 run mbot_gazebo exploration_node
ros2 run mbot_gazebo digital_twin_node

# QoS 示例(第7章)
ros2 run mbot_gazebo qos_example
```

## ⚠️ 已知问题(环境 bug)

本机 `ros-jazzy-gz-ros2-control` 1.2.19 存在上游已知 bug:`GazeboSimSystem::initSim`
在加载关节时对 Gazebo 组件无条件解引用导致段错误(官方 demo 同样崩溃,见
`mbot_gazebo/docs/known_issue_gz_ros2_control_segfault.md`)。**等该包修复/重建后可正常运行。**

## 与教程原文的差异说明
1. **传感器插件**: 教程使用 `libgz_ros_ray_sensor.so` / `libgz_ros_camera.so`(旧版 Gazebo 写法),
   本仓库按 Gazebo Harmonic 原生实现: `gpu_lidar` / `camera` 传感器 + `ros_gz_bridge` 桥接。
2. **GPU 部分**: 本机无 NVIDIA 驱动(nvidia-smi 不可用),GPU 配置按教程记录但未实测。
3. **强化学习案例**(第6章): 需 `gymnasium` + `stable_baselines3` + 自定义环境,未包含在仓库中。
