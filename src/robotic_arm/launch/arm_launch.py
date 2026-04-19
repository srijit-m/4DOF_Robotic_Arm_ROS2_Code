from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='robotic_arm',
            executable='telemetry_node',
            name='telemetry_node'
        ),
        Node(
            package='robotic_arm',
            executable='serial_node',
            name='serial_node'
        ),
        Node(
            package='robotic_arm',
            executable='usbcam_subscriber_node',
            name='usbcam_subscriber_node'
        ),
        Node(
            package='robotic_arm',
            executable='usbcam_node',
            name='usbcam_node'
        ),
    ])