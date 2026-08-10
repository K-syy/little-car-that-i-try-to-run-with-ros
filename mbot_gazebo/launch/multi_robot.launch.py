import os
import re
import subprocess
import tempfile
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import ExecuteProcess
from launch_ros.parameter_descriptions import ParameterValue


def _xacro_to_urdf(pkg_share, prefix):
    """xacro -> URDF,并为多机器人场景统一加命名空间前缀"""
    xacro_path = os.path.join(pkg_share, 'urdf', 'mbot.xacro')
    urdf = subprocess.run(['xacro', xacro_path], capture_output=True, text=True, check=True).stdout
    if prefix:
        # 给所有 link/joint 名加前缀(处理 name="..." 和 reference="...")
        urdf = re.sub(r'(name|reference)="(?!\w+:)', f'\\1="{prefix}', urdf)
        # ros2_control 的 joint 名也要加(但避免重复处理)
    return urdf


def _xacro_to_sdf(pkg_share, prefix):
    """xacro -> SDF(含手动插入 ros2_control)"""
    urdf = _xacro_to_urdf(pkg_share, prefix)
    m = re.search(r'<ros2_control.*?</ros2_control>', urdf, re.S)
    ros2_control_xml = m.group(0) if m else ''
    with tempfile.NamedTemporaryFile('w', suffix='.urdf', delete=False) as f:
        f.write(urdf)
        urdf_path = f.name
    try:
        sdf = subprocess.run(
            ['gz', 'sdf', '-p', urdf_path], capture_output=True, text=True, check=True).stdout
        if ros2_control_xml:
            sdf = sdf.replace('</model>', ros2_control_xml + '\n  </model>')
        return sdf
    finally:
        os.unlink(urdf_path)


def generate_launch_description():
    pkg_share = get_package_share_directory('mbot_gazebo')

    # 第4章: 两个机器人,各自带命名空间
    urdf1 = _xacro_to_urdf(pkg_share, 'robot1')
    urdf2 = _xacro_to_urdf(pkg_share, 'robot2')
    sdf1 = _xacro_to_sdf(pkg_share, 'robot1')
    sdf2 = _xacro_to_sdf(pkg_share, 'robot2')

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
            'robot_description': ParameterValue(urdf1, value_type=str),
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
            'robot_description': ParameterValue(urdf2, value_type=str),
            'frame_prefix': 'robot2/',
            'use_sim_time': True,
        }],
    )

    spawn_robot1 = Node(
        package='ros_gz_sim',
        executable='create',
        output='screen',
        arguments=['-string', sdf1, '-name', 'robot1',
                   '-x', '0.0', '-y', '0.0', '-z', '0.1'],
    )

    spawn_robot2 = Node(
        package='ros_gz_sim',
        executable='create',
        output='screen',
        arguments=['-string', sdf2, '-name', 'robot2',
                   '-x', '1.0', '-y', '0.0', '-z', '0.1'],
    )

    return LaunchDescription([
        gz_sim,
        robot1_state_publisher,
        robot2_state_publisher,
        spawn_robot1,
        spawn_robot2,
    ])
