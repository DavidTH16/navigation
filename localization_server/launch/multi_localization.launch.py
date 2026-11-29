import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():

    tb4_t1_1_amcl_file = os.path.join(
        get_package_share_directory('localization_server'),
        'config',
        'tb4_t1_1_amcl_config.yaml'  # init post set as false
    )

    tb4_t2_1_amcl_file = os.path.join(
        get_package_share_directory('localization_server'),
        'config',
        'tb4_t2_1_amcl_config.yaml'  #init pse set as false
    )

    map_file = os.path.join(
        get_package_share_directory('map_server'),
        'maps',
        'tb4_area_two_robots.yaml'
    )

    rviz_config_file = os.path.join(
        get_package_share_directory('slam_apping'),
        'rviz',
        'mapper_rviz_multi_robot.rviz'
    )

    # Map Server node
    map_server = Node(
        package='nav2_map_server',
        executable='map_server',
        name='map_server',
        output='screen',
        parameters=[
            {'use_sim_time': True},
            {'topic_name': 'map'},
            {'frame_id': 'map'},
            {'yaml_filename': map_file}
        ]
    )

    # AMCL node for robot tb4_t1_1
    amcl_robot1_node = Node(
        package='nav2_amcl',
        executable='amcl',
        namespace="tb4_t1_1",
        name='amcl_robot1_node',
        output='screen',
        parameters=[
            tb4_t1_1_amcl_file,
            {'use_sim_time': True}
        ]
    )

    # AMCL node for robot tb4_t2_1
    amcl_robot2_node = Node(
        package='nav2_amcl',
        executable='amcl',
        namespace="tb4_t2_1",
        name='amcl_robot2_node',
        output='screen',
        parameters=[
            tb4_t2_1_amcl_file,
            {'use_sim_time': True}
        ]
    )

    # Lifecycle Manager
    lifecycle_manager_map_server_node = Node(
        package='nav2_lifecycle_manager',
        executable='lifecycle_manager',
        name='lifecycle_manager_map_server_node',
        output='screen',
        parameters=[
        {'use_sim_time': True},
        {'autostart': True},
        {'node_names': ['map_server']}]
    )

    # Lifecycle Manager
    lifecycle_manager_robot1_node = Node(
        package='nav2_lifecycle_manager',
        executable='lifecycle_manager',
        namespace="tb4_t1_1",
        name='lifecycle_manager_robot1_node',
        output='screen',
        parameters=[
        {'use_sim_time': True},
        {'autostart': True},
        {'node_names': ['amcl']}]
    )

    # Lifecycle Manager
    lifecycle_manager_robot2_node = Node(
        package='nav2_lifecycle_manager',
        executable='lifecycle_manager',
        namespace="tb4_t2_1",
        name='lifecycle_manager_robot2_node',
        output='screen',
        parameters=[
        {'use_sim_time': True},
        {'autostart': True},
        {'node_names': ['amcl']}]
    )

    # RViz2 node
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', rviz_config_file],
        parameters=[{'use_sim_time': True}]
    )

    return LaunchDescription([
        map_server,
        lifecycle_manager_map_server_node,
        amcl_robot1_node,
        lifecycle_manager_robot1_node,
        amcl_robot2_node,
        lifecycle_manager_robot2_node,
        rviz_node
    ])