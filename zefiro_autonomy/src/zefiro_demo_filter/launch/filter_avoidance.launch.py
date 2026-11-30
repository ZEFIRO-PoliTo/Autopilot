from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    default_config = PathJoinSubstitution([
        FindPackageShare('zefiro_demo'), 'config', 'demo.yaml'
    ])

    sensor_base_1 = Node(
        package='zefiro_demo',
        executable='fake_front_clearance_node',
        name='sensor_base_1',
        output='screen',
        remappings=[
            ('/zefiro/perception/front_clearance', '/zefiro/perception/sensor_1/front_clearance'),
        ],
    )

    sensor_base_2 = Node(
        package='zefiro_demo',
        executable='fake_front_clearance_node',
        name='sensor_base_2',
        output='screen',
        remappings=[
            ('/zefiro/perception/front_clearance', '/zefiro/perception/sensor_2/front_clearance'),
        ],
    )

    sensor_random_3 = Node(
        package='zefiro_demo_random',
        executable='random_front_clearance_node',
        name='sensor_random_3',
        output='screen',
        parameters=[{
            'min_clearance_m': 0.4,
            'max_clearance_m': 6.0,
            'invalid_probability': 0.2,
            'hold_duration_s': 1.5,
        }],
        remappings=[
            ('/zefiro/perception/front_clearance', '/zefiro/perception/sensor_3/front_clearance'),
        ],
    )

    filter_node = Node(
        package='zefiro_demo_filter',
        executable='clearance_filter_node',
        name='clearance_filter_node',
        output='screen',
        parameters=[{
            'tolerance_m': LaunchConfiguration('tolerance_m'),
        }],
    )

    downstream_nodes = [
        Node(
            package='zefiro_demo',
            executable=name,
            name=name,
            output='screen',
            parameters=[LaunchConfiguration('config')] if name == 'avoidance_node' else [],
        )
        for name in ('fake_goal_velocity_node', 'avoidance_node', 'logger_node')
    ]

    return LaunchDescription([
        DeclareLaunchArgument('config', default_value=default_config,
                            description='YAML configuration for avoidance'),
        DeclareLaunchArgument('tolerance_m', default_value='0.15',
                            description='Tolleranza massima (m) per considerare due sensori in accordo'),
        sensor_base_1,
        sensor_base_2,
        sensor_random_3,
        filter_node,
        *downstream_nodes,
    ])