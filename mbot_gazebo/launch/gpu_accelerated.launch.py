import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import ExecuteProcess


def generate_launch_description():
    pkg_share = get_package_share_directory('mbot_gazebo')
    world_path = os.path.join(pkg_share, 'worlds', 'mbot_gpu.sdf')

    # 第5章: GPU 加速 —— ogre2 渲染引擎 + 自定义 world(GPU 物理)
    gz_sim = ExecuteProcess(
        cmd=['gz', 'sim', '-v', '4', '--render-engine', 'ogre2', '-r', world_path],
        output='screen',
    )

    return LaunchDescription([
        gz_sim,
    ])
