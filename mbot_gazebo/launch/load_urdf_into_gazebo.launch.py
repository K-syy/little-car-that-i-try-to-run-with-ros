import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import ExecuteProcess, DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, Command
from launch_ros.actions import Node


def generate_launch_description():
    pkg_share = get_package_share_directory('mbot_gazebo')

    urdf_path = os.path.join(pkg_share, 'urdf', 'mbot.xacro')
    bridge_config = os.path.join(pkg_share, 'config', 'bridge.yaml')
    rviz_config = os.path.join(pkg_share, 'config', 'mbot.rviz')

    use_sim_time = DeclareLaunchArgument(
        'use_sim_time', default_value='true')

    # 第2章: 机器人模型发布(xacro -> URDF 后加载)
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[{
            'robot_description': Command(['xacro ', urdf_path]),
            'use_sim_time': LaunchConfiguration('use_sim_time'),
        }],
    )

    # 第2章: 启动 Gazebo(空世界)
    gz_sim = ExecuteProcess(
        cmd=['gz', 'sim', '-v', '4', '-r', 'empty.sdf'],
        output='screen',
    )

    # 第2章: 通过 ros_gz_sim create 加载机器人
    spawn_mbot = Node(
        package='ros_gz_sim',
        executable='create',
        output='screen',
        arguments=['-topic', '/robot_description', '-name', 'mbot'],
    )

    # 第3章: 传感器话题桥接(Gazebo <-> ROS2)
    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        output='screen',
        parameters=[{'config_file': bridge_config}],
    )

    # 第3章b: RViz2 可视化
    rviz = Node(
        package='rviz2',
        executable='rviz2',
        output='screen',
        arguments=['-d', rviz_config],
    )

    # 第2章c: 激活控制器(diff_drive 使小车响应 /cmd_vel)
    spawn_diff_drive = Node(
        package='controller_manager',
        executable='spawner',
        output='screen',
        arguments=['diff_drive_controller'],
    )
    spawn_left_wheel = Node(
        package='controller_manager',
        executable='spawner',
        output='screen',
        arguments=['left_wheel_controller'],
    )
    spawn_right_wheel = Node(
        package='controller_manager',
        executable='spawner',
        output='screen',
        arguments=['right_wheel_controller'],
    )

    return LaunchDescription([
        use_sim_time,
        robot_state_publisher,
        gz_sim,
        spawn_mbot,
        bridge,
        rviz,
        spawn_diff_drive,
        spawn_left_wheel,
        spawn_right_wheel,
    ])
