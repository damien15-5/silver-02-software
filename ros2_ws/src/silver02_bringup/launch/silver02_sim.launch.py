"""ROS 2 Humble launch file for Silver 02 URDF + robot_localization EKF."""

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    pkg = get_package_share_directory("silver02_bringup")
    urdf_path = os.path.join(pkg, "urdf", "silver02.urdf")
    ekf_path = os.path.join(pkg, "config", "ekf_robot_localization.yaml")

    with open(urdf_path, "r", encoding="utf-8") as f:
        robot_desc = f.read()

    return LaunchDescription([
        Node(
            package="robot_state_publisher",
            executable="robot_state_publisher",
            name="robot_state_publisher",
            parameters=[{"robot_description": robot_desc}],
        ),
        Node(
            package="robot_localization",
            executable="ekf_node",
            name="ekf_filter_node",
            parameters=[ekf_path],
        ),
    ])
