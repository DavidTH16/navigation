from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():

    initial_pose_node = Node(
        package='localization_server',
        executable='initial_pose_pub',
        name='initial_pose_node',
        output='screen',
        parameters=[{'use_sim_time': True}]
    )

    return LaunchDescription([
        initial_pose_node
    ])