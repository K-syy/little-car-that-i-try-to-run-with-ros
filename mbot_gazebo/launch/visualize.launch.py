"""可视化专用 launch:显示 mbot 模型 + 传感器数据(RViz)

绕过 gz_ros2_control 环境 bug(controller_manager 崩溃):
- 不启动 spawner(避免死循环等待)
- 用临时 joint_state 发布器提供轮子关节位置,使 TF 树完整
- 模型仍加载进 Gazebo,传感器(/scan /camera)仍桥接
"""
import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, PathJoinSubstitution, LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    pkg_share = get_package_share_directory('mbot_gazebo')

    # robot_state_publisher: 发布 URDF + TF
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[{
            'robot_description': ParameterValue(
                Command(['xacro ', os.path.join(pkg_share, 'urdf', 'mbot.xacro')]),
                value_type=str),
            'use_sim_time': True,
        }],
    )

    # 临时 joint_state 发布器(替代崩溃的 controller_manager)
    joint_state_publisher = Node(
        package='mbot_gazebo',
        executable='joint_state_publisher_node',
        output='screen',
    )

    # Gazebo
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            PathJoinSubstitution([FindPackageShare('ros_gz_sim'), 'launch', 'gz_sim.launch.py'])
        ]),
        launch_arguments=[('gz_args', [' -r -v 4 empty.sdf'])],
    )

    # create 加载模型
    spawn_mbot = Node(
        package='ros_gz_sim',
        executable='create',
        output='screen',
        arguments=['-topic', 'robot_description', '-name', 'mbot', '-allow_renaming', 'true'],
    )

    # 传感器桥接
    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        output='screen',
        parameters=[{'config_file': os.path.join(pkg_share, 'config', 'bridge.yaml')}],
    )

    # RViz2
    rviz = Node(
        package='rviz2',
        executable='rviz2',
        output='screen',
        arguments=['-d', os.path.join(pkg_share, 'config', 'mbot.rviz')],
    )

    return LaunchDescription([
        gazebo,
        robot_state_publisher,
        joint_state_publisher,
        spawn_mbot,
        bridge,
        rviz,
    ])
