#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Takehiro Marumo
# SPDX-License-Identifier: BSD-3-Clause

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    focus_duration_arg = DeclareLaunchArgument(
        'focus_duration_sec',
        default_value='1500',
        description='Focus duration in seconds',
    )
    break_duration_arg = DeclareLaunchArgument(
        'break_duration_sec',
        default_value='600',
        description='Break duration in seconds',
    )
    enable_notify_arg = DeclareLaunchArgument(
        'enable_desktop_notification',
        default_value='false',
        description='Enable desktop notification via notify-send',
    )

    node = Node(
        package='focus_shield',
        executable='focus_shield',
        name='focus_shield',
        output='screen',
        parameters=[{
            'focus_duration_sec': LaunchConfiguration('focus_duration_sec'),
            'break_duration_sec': LaunchConfiguration('break_duration_sec'),
            'enable_desktop_notification': LaunchConfiguration(
                'enable_desktop_notification'
            ),
        }],
    )

    return LaunchDescription([
        focus_duration_arg,
        break_duration_arg,
        enable_notify_arg,
        node,
    ])

