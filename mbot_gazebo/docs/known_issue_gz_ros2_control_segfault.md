# 已知问题: gz_ros2_control initSim 段错误(环境 bug)

**状态**: 已确认是环境/上游 bug,非本项目代码问题。等环境修复后本项目可直接运行。

## 症状

运行 `ros2 launch mbot_gazebo load_urdf_into_gazebo.launch.py` 后:
1. ✅ Gazebo 正常启动,模型创建成功(`Entity creation successful`)
2. ✅ 传感器话题桥接正常(`/scan`、`/camera/image_raw`)
3. ❌ controller_manager 收到 `/robot_description` 后崩溃:
   ```
   [gazebo-1] [gz_ros_control]: Loading joint: left_wheel_joint
   [gazebo-1] Segmentation fault (Address not mapped to object [0x1])
   ```
   或 `Segmentation fault (Invalid permissions for mapped object)`

## 根因

`ros-jazzy-gz-ros2-control` 1.2.19 的 `GazeboSimSystem::initSim` 对 Gazebo ECM 组件
**无条件解引用**(`_ecm.Component<JointType>(simjoint)->Data()`),组件缺失时直接段错误。
这是 GitHub 上已确认的已知 bug(无修复):
- ros2_control#1819 (Jazzy, 2024-10)
- gz_ros2_control#636 (Harmonic diff_drive demo)
- gz_ros2_control#848 (rolling/gz-sim10, 2026-05 仍 open)

## 验证(官方 demo 同样崩溃)

用 gazebosim 官方 `gz_ros2_control_demos` 的 `diff_drive_example.launch.py`
(官方原始文件)在本机运行,同样在 `Loading joint: left_wheel_joint` 后段错误。
**证明与本项目代码无关。**

## 已排除的原因

- ❌ URDF/ros2_control 配置错误(已与官方 demo 逐行对照)
- ❌ 命名空间前缀问题(单机无前缀版本同样崩溃)
- ❌ LD_LIBRARY_PATH / 库链接(全部库链接正常,版本匹配)
- ❌ 关节类型(continuous 与 revolute 均崩溃)
- ❌ state interface 种类(position/velocity 单独均崩溃)

## 环境信息

- Ubuntu 24.04 + ROS2 Jazzy
- ros-jazzy-gz-ros2-control: 1.2.19-1noble.20260615.171757
- ros-jazzy-gz-sim-vendor: 0.0.10-1noble.20260604.111001 (gz-sim 8.11.0)
- ros-jazzy-ros2-control: 4.42.2

## 可行的修复方案(等环境修复时参考)

1. **从源码构建 gz_ros2_control jazzy 分支** 覆盖二进制包(issue #105 验证有效)
2. **升级 gz_ros2_control** 到含修复的版本(如有)
3. 改用 `mock_components/MockSystem` 硬件接口绕过 gz 侧(仅验证控制逻辑)

## 临时验证方式(不依赖 gz_ros2_control)

项目其他部分均可独立验证:
- `ros2 launch mbot_gazebo gpu_accelerated.launch.py` — 纯 Gazebo world 启动
- 传感器/模型: Gazebo 中可见 mbot 模型与传感器数据
- 控制器逻辑: 待环境修复后运行 `ros2 launch mbot_gazebo load_urdf_into_gazebo.launch.py`
