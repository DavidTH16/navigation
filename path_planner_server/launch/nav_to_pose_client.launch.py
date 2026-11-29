from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():

    navigation_client = Node(
        package='path_planner_server',
        executable='nav_to_pose_action',
        name='nav_to_pose_action_client',
        output='screen',
        parameters=[{'use_sim_time': True}]
    )

    return LaunchDescription([
        navigation_client
    ])