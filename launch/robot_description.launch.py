import os
import shlex
import subprocess

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def launch_setup(context, *args, **kwargs):
    # sura_bringup has already rendered the xacro and passes the result.
    robot_description = LaunchConfiguration("robot_description").perform(context)
    if not robot_description:
        xacro_file = os.path.join(
            get_package_share_directory("blueboat_description"),
            LaunchConfiguration("xacro_file").perform(context),
        )
        xacro_arguments = LaunchConfiguration("xacro_arguments").perform(context).strip()
        robot_description = subprocess.check_output(
            ["xacro", xacro_file, *shlex.split(xacro_arguments)], text=True
        )

    return [
        Node(
            package="robot_state_publisher",
            executable="robot_state_publisher",
            name="robot_state_publisher",
            parameters=[{"robot_description": ParameterValue(robot_description, value_type=str)}],
            output="screen",
        )
    ]


def generate_launch_description():
    return LaunchDescription(
        [
            DeclareLaunchArgument("xacro_file", default_value=os.path.join("urdf", "blueboat.urdf.xacro")),
            DeclareLaunchArgument("xacro_arguments", default_value=""),
            DeclareLaunchArgument("robot_description", default_value=""),
            OpaqueFunction(function=launch_setup),
        ]
    )
