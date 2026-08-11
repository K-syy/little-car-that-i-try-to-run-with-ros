from setuptools import find_packages, setup
import os
from glob import glob

package_name = 'mbot_gazebo'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.py')),
        (os.path.join('share', package_name, 'urdf'), glob('urdf/*')),
        (os.path.join('share', package_name, 'config'), glob('config/*.yaml')),
        (os.path.join('share', package_name, 'config'), glob('config/*.rviz')),
        (os.path.join('share', package_name, 'worlds'), glob('worlds/*')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='K-syy',
    maintainer_email='192429833+K-syy@users.noreply.github.com',
    description='mbot 差速驱动机器人 ROS2 Jazzy + Gazebo Harmonic 仿真包',
    license='MIT',
    entry_points={
        'console_scripts': [
            'multi_robot_coordinator = mbot_gazebo.multi_robot_coordinator:main',
            'exploration_node = mbot_gazebo.exploration_node:main',
            'digital_twin_node = mbot_gazebo.digital_twin_node:main',
            'qos_example = mbot_gazebo.qos_example:main',
            'joint_state_publisher_node = mbot_gazebo.joint_state_publisher_node:main',
        ],
    },
)
