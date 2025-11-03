#!/usr/bin/env python3
"""
Simple G1 Control Launch File
Uses ros2_control with only basic controllers - no BeyondMimic policy needed!

Usage:
    ros2 launch g1_basic_control.launch.py network_interface:=enp3s0
"""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import Command, FindExecutable, PathJoinSubstitution, LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    # Declare arguments
    robot_type_arg = DeclareLaunchArgument(
        'robot_type',
        default_value='g1',
        description='Robot type (g1, h1, etc.)'
    )
    
    network_interface_arg = DeclareLaunchArgument(
        'network_interface',
        description='Network interface name (e.g., enp3s0, eth0)'
    )

    # Generate robot description with hardware interface
    robot_type = LaunchConfiguration('robot_type')
    network_interface = LaunchConfiguration('network_interface')
    
    controllers_yaml = PathJoinSubstitution([
        FindPackageShare("g1_ros2_control"),
        "config",
        "controllers.yaml"
    ])

    robot_description_command = Command([
        PathJoinSubstitution([FindExecutable(name='xacro')]),
        " ",
        PathJoinSubstitution([
            FindPackageShare("unitree_description"),
            "urdf",
            robot_type,
            "robot.xacro"
        ]),
        " ", "robot_type:=", robot_type,
        " ", "simulation:=", "false",
        " ", "network_interface:=", network_interface
    ])

    robot_description = {"robot_description": robot_description_command}

    # Robot state publisher - publishes TF tree
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[robot_description, {
            'publish_frequency': 100.0,
        }],
    )

    # ros2_control node - the core control loop
    control_node = Node(
        package="controller_manager",
        executable="ros2_control_node",
        parameters=[robot_description, controllers_yaml],
        output="both",
        respawn=True,
    )

    # Spawn standby controller (safe position control)
    spawn_standby_controller = Node(
        package="controller_manager",
        executable="spawner",
        arguments=["standby_controller"],
        output="screen",
    )
    
    # # Spawn joint state broadcaster (publishes /joint_states for visualization)
    # spawn_joint_state_broadcaster = Node(
    #     package="controller_manager",
    #     executable="spawner",
    #     arguments=["joint_state_broadcaster"],
    #     output="screen",
    # )

    return LaunchDescription([
        robot_type_arg,
        network_interface_arg,
        robot_state_publisher,
        control_node,
        # spawn_joint_state_broadcaster,
        spawn_standby_controller,
    ])
