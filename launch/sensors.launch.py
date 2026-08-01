"""Common sensor/odometry pipeline shared by mapping and localization.

Starts: OAK-D depthai driver, VINS-Fusion odometry, IMU frame fixer, and the
two topic_tools transforms that patch the stereo camera_info Tx (baseline).
"""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, SetEnvironmentVariable
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    depthai_params_file_arg = DeclareLaunchArgument(
        'depthai_params_file',
        default_value=os.path.join(
            get_package_share_directory('oak_vins_rtabmap_bringup'),
            'config', 'oak_d_pro_vio.yaml'),
        description='Params file passed to depthai_ros_driver for the OAK-D Pro camera.')

    camera_name_arg = DeclareLaunchArgument(
        'camera_name',
        default_value='oak',
        description='Name of the depthai camera / node namespace.')

    vins_config_path_arg = DeclareLaunchArgument(
        'vins_config_path',
        default_value=os.path.join(
            get_package_share_directory('vins'),
            'config', 'oak_d_baseline', 'conf.yaml'),
        description='VINS-Fusion config file for the OAK-D baseline stereo camera.')

    # When oak driver + VINS + RTAB-Map all run in the same launch, brief host
    # scheduling stalls can exceed the XLink USB watchdog's 1.5s timeout,
    # causing the OAK-D firmware to self-reset (see crash dumps under
    # ~/.cache/depthai/crashdumps). That mid-stream reset corrupts VINS
    # odometry and breaks mapping. Disable the watchdog since a supervised
    # bringup doesn't need the device to auto-reset on host loss.
    disable_depthai_watchdog = SetEnvironmentVariable('DEPTHAI_WATCHDOG', '0')

    depthai_driver = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory('depthai_ros_driver_v3'),
                'launch', 'driver.launch.py')),
        launch_arguments={
            'params_file': LaunchConfiguration('depthai_params_file'),
            'name': LaunchConfiguration('camera_name'),
        }.items())

    vins_node = Node(
        package='vins',
        executable='vins_node',
        name='vins_node',
        output='screen',
        arguments=[LaunchConfiguration('vins_config_path')])

    imu_frame_fixer_node = Node(
        package='imu_frame_fixer',
        executable='imu_frame_fixer_node',
        name='imu_frame_fixer_node',
        output='screen')

    left_camera_info_fixer = Node(
        package='topic_tools',
        executable='transform',
        name='left_camera_info_fixer',
        output='screen',
        arguments=[
            '/oak/left/camera_info',
            '/oak/left/camera_info_fixed',
            'sensor_msgs/msg/CameraInfo',
            '(m.p.__setitem__(3, 0.0) or m)',
            '--wait-for-start',
        ])

    right_camera_info_fixer = Node(
        package='topic_tools',
        executable='transform',
        name='right_camera_info_fixer',
        output='screen',
        arguments=[
            '/oak/right/camera_info',
            '/oak/right/camera_info_fixed',
            'sensor_msgs/msg/CameraInfo',
            '(m.p.__setitem__(3, -m.k[0]*0.075) or m)',
            '--wait-for-start',
        ])

    return LaunchDescription([
        depthai_params_file_arg,
        camera_name_arg,
        vins_config_path_arg,
        disable_depthai_watchdog,
        depthai_driver,
        vins_node,
        imu_frame_fixer_node,
        left_camera_info_fixer,
        right_camera_info_fixer,
    ])
