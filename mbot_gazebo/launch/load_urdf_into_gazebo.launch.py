import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import ExecuteProcess, DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    pkg_share = get_package_share_directory('mbot_gazebo')

    urdf_path = os.path.join(pkg_share, 'urdf', 'mbot.xacro')

    use_sim_time = DeclareLaunchArgument(
        'use_sim_time', default_value='true')

    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[{
            'robot_description': LaunchConfiguration('robot_description', default=''),
            'use_sim_time': LaunchConfiguration('use_sim_time'),
        }],
        arguments=[urdf_path],
    )

    # 文章第2章: 启动 Gazebo(空世界)+ 通过 ros_gz_sim create 加载机器人
    gz_sim = ExecuteProcess(
        cmd=['gz', 'sim', '-v', '4', '-r', 'empty.sdf'],
        output='screen',
    )

    spawn_mbot = Node(
        package='ros_gz_sim',
        executable='create',
        output='screen',
        arguments=['-topic', '/robot_description', '-name', 'mbot'],
    )

    return LaunchDescription([
        use_sim_time,
        robot_state_publisher,
        gz_sim,
        spawn_mbot,
    ])
