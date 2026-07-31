"""Mapping mode: OAK-D + VINS-Fusion odometry feeding RTAB-Map, building a new map.

Equivalent of running sensors.launch.py together with:
  ros2 launch rtabmap_launch rtabmap.launch.py \
    rtabmap_args:="--delete_db_on_start --Stereo/MinDisparity 3.0 --Vis/MaxDepth 7.5 --Grid/RangeMax 7.5" \
    localization:=false stereo:=true frame_id:=oak_parent_frame \
    odom_topic:=/vins_fusion/odometry approx_sync:=true qos:=2 \
    topic_queue_size:=100 sync_queue_size:=100 wait_for_transform:=1.0 \
    left_image_topic:=/oak/left/image_rect right_image_topic:=/oak/right/image_rect \
    left_camera_info_topic:=/oak/left/camera_info_fixed right_camera_info_topic:=/oak/right/camera_info_fixed \
    visual_odometry:=false database_path:=... rtabmap_viz:=true rviz:=false
"""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    database_path_arg = DeclareLaunchArgument(
        'database_path',
        default_value=os.path.join(os.path.expanduser('~'), '.ros', 'rtabmap_oak_vins.db'),
        description='RTAB-Map database path (deleted and recreated on start in mapping mode).')

    rtabmap_viz_arg = DeclareLaunchArgument(
        'rtabmap_viz', default_value='true', description='Launch rtabmap_viz.')

    rviz_arg = DeclareLaunchArgument(
        'rviz', default_value='false', description='Launch RViz.')

    frame_id_arg = DeclareLaunchArgument(
        'frame_id', default_value='oak_parent_frame', description='Fixed base frame id.')

    rtabmap_start_delay_arg = DeclareLaunchArgument(
        'rtabmap_start_delay',
        default_value='8.0',
        description='Seconds to wait after the sensor pipeline starts before starting '
                     'RTAB-Map, so VINS-Fusion has time to converge (gravity alignment, '
                     'extrinsic self-calibration) instead of baking noisy early odometry '
                     'into the map. Keep the camera still during this window.')

    sensors = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory('oak_vins_rtabmap_bringup'),
                'launch', 'sensors.launch.py')))

    rtabmap = TimerAction(
        period=LaunchConfiguration('rtabmap_start_delay'),
        actions=[IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(
                    get_package_share_directory('rtabmap_launch'),
                    'launch', 'rtabmap.launch.py')),
            launch_arguments={
                'namespace': 'rtabmap',
                'rtabmap_args': '--delete_db_on_start --Stereo/MinDisparity 3.0 '
                                 '--Vis/MaxDepth 7.5 --Grid/RangeMax 7.5',
                'localization': 'false',
                'stereo': 'true',
                'frame_id': LaunchConfiguration('frame_id'),
                'odom_topic': '/vins_fusion/odometry',
                'approx_sync': 'true',
                'qos': '2',
                'topic_queue_size': '100',
                'sync_queue_size': '100',
                'wait_for_transform': '1.0',
                'left_image_topic': '/oak/left/image_rect',
                'right_image_topic': '/oak/right/image_rect',
                'left_camera_info_topic': '/oak/left/camera_info_fixed',
                'right_camera_info_topic': '/oak/right/camera_info_fixed',
                'visual_odometry': 'false',
                'database_path': LaunchConfiguration('database_path'),
                'rtabmap_viz': LaunchConfiguration('rtabmap_viz'),
                'rviz': LaunchConfiguration('rviz'),
            }.items())])

    return LaunchDescription([
        database_path_arg,
        rtabmap_viz_arg,
        rviz_arg,
        frame_id_arg,
        rtabmap_start_delay_arg,
        sensors,
        rtabmap,
    ])
