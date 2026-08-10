import os
import tempfile
import subprocess
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import ExecuteProcess
from launch.substitutions import LaunchConfiguration


def _xacro_to_urdf(pkg_share, robot_name):
    """用 xacro 处理得到带命名空间的 URDF 字符串"""
    xacro_path = os.path.join(pkg_share, 'urdf', 'mbot.xacro')
    result = subprocess.run(
        ['xacro', xacro_path, f'robot_name:={robot_name}'],
        capture_output=True, text=True, check=True)
    return result.stdout


def generate_launch_description():
    pkg_share = get_package_share_directory('mbot_gazebo')

    # 第4章: 两个机器人,各自带命名空间
    urdf1 = _xacro_to_urdf(pkg_share, 'robot1')
    urdf2 = _xacro_to_urdf(pkg_share, 'robot2')

    gz_sim = ExecuteProcess(
        cmd=['gz', 'sim', '-v', '4', '-r', 'empty.sdf'],
        output='screen',
    )

    robot1_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot1_state_publisher',
        output='screen',
        parameters=[{
            'robot_description': urdf1,
            'frame_prefix': 'robot1/',
            'use_sim_time': True,
        }],
    )

    robot2_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot2_state_publisher',
        output='screen',
        parameters=[{
            'robot_description': urdf2,
            'frame_prefix': 'robot2/',
            'use_sim_time': True,
        }],
    )

    spawn_robot1 = Node(
        package='ros_gz_sim',
        executable='create',
        output='screen',
        arguments=['-topic', '/robot1/robot_description', '-name', 'robot1',
                   '-x', '0.0', '-y', '0.0', '-z', '0.1'],
    )

    spawn_robot2 = Node(
        package='ros_gz_sim',
        executable='create',
        output='screen',
        arguments=['-topic', '/robot2/robot_description', '-name', 'robot2',
                   '-x', '1.0', '-y', '0.0', '-z', '0.1'],
    )

    return LaunchDescription([
        gz_sim,
        robot1_state_publisher,
        robot2_state_publisher,
        spawn_robot1,
        spawn_robot2,
    ])
