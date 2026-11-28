from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    default_config = PathJoinSubstitution([
        FindPackageShare('zefiro_demo'), 'config', 'demo.yaml'
    ])

    random_sensor_node = Node(
        package='zefiro_demo_random',
        executable='random_front_clearance_node',
        name='random_front_clearance_node',
        output='screen',
        parameters=[{
            'min_clearance_m': LaunchConfiguration('min_clearance_m'),
            'max_clearance_m': LaunchConfiguration('max_clearance_m'),
            'invalid_probability': LaunchConfiguration('invalid_probability'),
            'hold_duration_s': LaunchConfiguration('hold_duration_s'),
            'seed': LaunchConfiguration('seed'),
        }],
    )

    existing_nodes = [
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
        DeclareLaunchArgument('min_clearance_m', default_value='0.4',
                            description='Minimum generated distance (m)'),
        DeclareLaunchArgument('max_clearance_m', default_value='6.0',
                            description='Maximum generated distance (m)'),
        DeclareLaunchArgument('invalid_probability', default_value='0.15',
                            description='Probability of publishing -1.0 (invalid reading)'),
        DeclareLaunchArgument('hold_duration_s', default_value='2.0',
                            description='Duration in seconds to hold each sampled value'),
        DeclareLaunchArgument('seed', default_value='-1',
                            description='RNG seed (-1 for non-deterministic)'),
        random_sensor_node,
        *existing_nodes,
    ])