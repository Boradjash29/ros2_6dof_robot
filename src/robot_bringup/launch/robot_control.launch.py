from launch import LaunchDescription
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os
import xacro
def generate_launch_description():
    pkg_bringup = get_package_share_directory('robot_bringup')
    pkg_description = get_package_share_directory('robot_description')
    controllers_config = os.path.join(pkg_bringup, 'config', 'robot_controllers.yaml')
    xacro_file = os.path.join(pkg_description, 'urdf', 'robot.urdf.xacro')
    robot_description_config = xacro.process_file(xacro_file)
    robot_description = {'robot_description': robot_description_config.toxml()}
    control_node = Node(
        package='controller_manager',
        executable='ros2_control_node',
        parameters=[robot_description, controllers_config],
        output='screen',
    )
    joint_state_broadcaster_spawner = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['joint_state_broadcaster', '--controller-manager', '/controller_manager'],
    )
    joint_trajectory_controller_spawner = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['joint_trajectory_controller', '--controller-manager', '/controller_manager'],
    )
    return LaunchDescription([
        control_node,
        joint_state_broadcaster_spawner,
        joint_trajectory_controller_spawner,
    ])