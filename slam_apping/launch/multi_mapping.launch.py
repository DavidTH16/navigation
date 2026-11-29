"""
This file lauches the async_slam_toolbox_node from the 
slam_toolbox package, using the following configuratio:
- Node name: slam_toolbox
- Output: screen
- Simulation time: enabled (use_sim_time:True)
- Configuration file: slam_config.yaml, located in confi directory of your
slam_mapping package
"""
import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():

    config_file = os.path.join(
        get_package_share_directory('slam_apping'),
        'config',
        'slam_config_multi.yaml'
    )

    slam_node = Node(
        package='slam_toolbox',
        executable='async_slam_toolbox_node',
        name='slam_toolbox',
        output='screen',
        parameters=[
            config_file,
            {'use_sim_time': True}
        ]
    )

    return LaunchDescription([
        slam_node
    ])