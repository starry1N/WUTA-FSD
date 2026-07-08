from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    # Launch arguments
    pointcloud_topic_arg = DeclareLaunchArgument(
        'pointcloud_topic',
        default_value='/hesai/pandar',
        description='Raw point cloud topic from Hesai 128-line LiDAR'
    )

    lidar_frame_arg = DeclareLaunchArgument(
        'lidar_frame',
        default_value='lidar',
        description='LiDAR frame ID used by KISS-ICP and TF tree'
    )

    lidar_x_arg = DeclareLaunchArgument('lidar_x', default_value='0.0')
    lidar_y_arg = DeclareLaunchArgument('lidar_y', default_value='0.0')
    lidar_z_arg = DeclareLaunchArgument('lidar_z', default_value='0.0')
    lidar_roll_arg = DeclareLaunchArgument('lidar_roll', default_value='0.0')
    lidar_pitch_arg = DeclareLaunchArgument('lidar_pitch', default_value='0.0')
    lidar_yaw_arg = DeclareLaunchArgument('lidar_yaw', default_value='0.0')

    kiss_icp_config = PathJoinSubstitution([
        FindPackageShare('kiss_icp_wrapper'), 'config', 'kiss_icp_hesai128.yaml'
    ])

    ekf_config = PathJoinSubstitution([
        FindPackageShare('localization_manager'), 'config', 'ekf.yaml'
    ])

    # KISS-ICP node (from kiss-icp package)
    kiss_icp_node = Node(
        package='kiss_icp',
        executable='kiss_icp_node',
        name='kiss_icp_node',
        parameters=[kiss_icp_config],
        remappings=[
            ('pointcloud_topic', LaunchConfiguration('pointcloud_topic')),
        ],
        output='screen',
    )

    # robot_localization EKF node
    ekf_node = Node(
        package='robot_localization',
        executable='ekf_node',
        name='ekf_node',
        parameters=[ekf_config],
        output='screen',
    )

    # Localization manager (mode switcher)
    localization_manager_node = Node(
        package='localization_manager',
        executable='localization_manager_node',
        name='localization_manager',
        output='screen',
    )

    static_lidar_tf = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='base_link_to_lidar_tf',
        arguments=[
            LaunchConfiguration('lidar_x'),
            LaunchConfiguration('lidar_y'),
            LaunchConfiguration('lidar_z'),
            LaunchConfiguration('lidar_roll'),
            LaunchConfiguration('lidar_pitch'),
            LaunchConfiguration('lidar_yaw'),
            'base_link',
            LaunchConfiguration('lidar_frame'),
        ],
        output='screen',
    )

    return LaunchDescription([
        pointcloud_topic_arg,
        lidar_frame_arg,
        lidar_x_arg,
        lidar_y_arg,
        lidar_z_arg,
        lidar_roll_arg,
        lidar_pitch_arg,
        lidar_yaw_arg,
        static_lidar_tf,
        kiss_icp_node,
        ekf_node,
        localization_manager_node,
    ])
