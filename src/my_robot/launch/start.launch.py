import os
from launch import LaunchDescription
from launch.actions import ExecuteProcess, TimerAction
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import xacro

def generate_launch_description():
    pkg = get_package_share_directory('my_robot')
    urdf_file = os.path.join(pkg, 'urdf', 'robot.urdf.xacro')
    world_file = os.path.join(pkg, 'worlds', 'obstacles.sdf')
    robot_desc = xacro.process_file(urdf_file).toxml()

    return LaunchDescription([

        # Start Gazebo with our world
        ExecuteProcess(
            cmd=['gz', 'sim', world_file],
            output='screen'
        ),

        # Publish robot description
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            parameters=[{'robot_description': robot_desc,
                         'use_sim_time': True}],
            output='screen'
        ),

        # Spawn robot into Gazebo after 3 seconds
        TimerAction(period=3.0, actions=[
            Node(
                package='ros_gz_sim',
                executable='create',
                arguments=['-name', 'my_robot',
                           '-string', robot_desc,
                           '-x', '0', '-y', '0', '-z', '0.1'],
                output='screen'
            )
        ]),

        # Bridge Gazebo topics to ROS 2
        TimerAction(period=4.0, actions=[
            Node(
                package='ros_gz_bridge',
                executable='parameter_bridge',
                arguments=[
                    '/scan@sensor_msgs/msg/LaserScan@gz.msgs.LaserScan',
                    '/cmd_vel@geometry_msgs/msg/Twist@gz.msgs.Twist',
                    '/clock@rosgraph_msgs/msg/Clock@gz.msgs.Clock',
                ],
                output='screen'
            )
        ]),

        # Start obstacle avoider after 5 seconds
        TimerAction(period=5.0, actions=[
            Node(
                package='my_robot',
                executable='obstacle_avoider',
                name='obstacle_avoider',
                parameters=[{'use_sim_time': True}],
                output='screen'
            )
        ]),

        # Start RViz2
        TimerAction(period=4.0, actions=[
            Node(
                package='rviz2',
                executable='rviz2',
                name='rviz2',
                output='screen'
            )
        ]),
    ])
