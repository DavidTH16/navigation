import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():

    config_file = os.path.join(
        get_package_share_directory('localization_server'),
        'config',
        'amcl_config.yaml'  #amcl_config.yaml -> orinigal file, amcl_config_intialized.yaml
    )

    map_file = os.path.join(
        get_package_share_directory('map_server'),
        'maps',
        'my_map.yaml'
    )

    rviz_config_file = os.path.join(
        get_package_share_directory('path_planner_server'),
        'rviz',
        'map_global_cost.rviz'
    )

    planner_yaml = os.path.join(
        get_package_share_directory('path_planner_server'),
        'config',
        'planner_server.yaml'
    )

    controller_yaml = os.path.join(
        get_package_share_directory('path_planner_server'),
        'config',
        'controller.yaml'
    )

    recovery_yaml = os.path.join(
        get_package_share_directory('path_planner_server'),
        'config',
        'recovery.yaml'
    )

    bt_navigator_yaml = os.path.join(
        get_package_share_directory('path_planner_server'),
        'config',
        'bt_navigator.yaml'
    )

    # Map Server node
    map_server = Node(
        package='nav2_map_server',
        executable='map_server',
        name='map_server',
        output='screen',
        parameters=[
            {'use_sim_time': True},
            {'yaml_filename': map_file}
        ]
    )

    # AMCL node
    amcl_node = Node(
        package='nav2_amcl',
        executable='amcl',
        name='amcl',
        output='screen',
        parameters=[
            config_file,
            {'use_sim_time': True}
        ]
    )

    planner_server = Node(
        package='nav2_planner',
        executable='planner_server',
        name='planner_server',
        output='screen',
        parameters=[planner_yaml]
    )

    controller_server = Node(
        package='nav2_controller',
        executable='controller_server',
        name='controller_server',
        output='screen',
        parameters=[controller_yaml]
    )

    behavior_server = Node(
        package='nav2_behaviors',
        executable='behavior_server',
        name='behavior_server',
        output='screen',
        parameters=[recovery_yaml]
    )

    bt_navigator = Node(
        package='nav2_bt_navigator',
        executable='bt_navigator',
        name='bt_navigator',
        output='screen',
        parameters=[bt_navigator_yaml]
    )

    # Lifecycle Manager
    lifecycle_manager_node = Node(
        package='nav2_lifecycle_manager',
        executable='lifecycle_manager',
        name='lifecycle_manager_localization',
        output='screen',
        parameters=[
        {'use_sim_time': True},
        {'autostart': True},
        {'node_names': ['map_server', 'amcl', 'planner_server', 'controller_server', 'behavior_server', 'bt_navigator']}]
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
        amcl_node,
        planner_server,
        controller_server,
        behavior_server,
        bt_navigator,
        lifecycle_manager_node,
        rviz_node
    ])