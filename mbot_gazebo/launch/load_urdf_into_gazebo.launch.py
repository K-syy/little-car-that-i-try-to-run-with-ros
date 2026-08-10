import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, RegisterEventHandler, OpaqueFunction
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, FindExecutable, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    pkg_share = get_package_share_directory('mbot_gazebo')
    use_sim_time = LaunchConfiguration('use_sim_time', default='true')

    # 第2章: robot_state_publisher 发布 URDF(经 xacro)
    def robot_state_publisher(context):
        robot_description_content = Command([
            PathJoinSubstitution([FindExecutable(name='xacro')]),
            ' ',
            PathJoinSubstitution([FindPackageShare('mbot_gazebo'), 'urdf', 'mbot.xacro']),
        ])
        node = Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            output='screen',
            parameters=[{'robot_description': ParameterValue(robot_description_content, value_type=str)}],
        )
        return [node]

    # 第2章: create 从 /robot_description 话题加载(官方模式)
    gz_spawn_entity = Node(
        package='ros_gz_sim',
        executable='create',
        output='screen',
        arguments=['-topic', 'robot_description', '-name', 'mbot', '-allow_renaming', 'true'],
    )

    # 第2章c: 激活控制器(create 成功后再 spawn,官方链式模式)
    diff_drive_spawner = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['diff_drive_controller'],
    )
    left_wheel_spawner = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['left_wheel_controller'],
    )
    right_wheel_spawner = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['right_wheel_controller'],
    )

    # 第3章: 传感器桥接
    bridge_config = os.path.join(pkg_share, 'config', 'bridge.yaml')
    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        output='screen',
        parameters=[{'config_file': bridge_config}],
    )

    # 第3章b: RViz2
    rviz_config = os.path.join(pkg_share, 'config', 'mbot.rviz')
    rviz = Node(
        package='rviz2',
        executable='rviz2',
        output='screen',
        arguments=['-d', rviz_config],
    )

    ld = LaunchDescription([
        # 启动 Gazebo
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource([
                PathJoinSubstitution([FindPackageShare('ros_gz_sim'), 'launch', 'gz_sim.launch.py'])
            ]),
            launch_arguments=[('gz_args', [' -r -v 4 empty.sdf'])],
        ),
        RegisterEventHandler(
            event_handler=OnProcessExit(
                target_action=gz_spawn_entity,
                on_exit=[diff_drive_spawner],
            )
        ),
        RegisterEventHandler(
            event_handler=OnProcessExit(
                target_action=diff_drive_spawner,
                on_exit=[left_wheel_spawner],
            )
        ),
        RegisterEventHandler(
            event_handler=OnProcessExit(
                target_action=left_wheel_spawner,
                on_exit=[right_wheel_spawner],
            )
        ),
        bridge,
        rviz,
        gz_spawn_entity,
        DeclareLaunchArgument('use_sim_time', default_value='true'),
    ])
    ld.add_action(OpaqueFunction(function=robot_state_publisher))
    return ld
