#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import serial

"""This program subscribes to the led_data topic, gets this
data and then sends it over serial to the esp32"""
class SerialBridge(Node):
    def __init__(self):
        super().__init__("serial_bridge")
        self.get_logger().info("Node Started...")
        self.esp32 = serial.Serial("/dev/ttyUSB0",115200)
        if(self.esp32.is_open):
            self.get_logger().info("Communication with esp32 established...")
        self.led_data_subscriber_ = self.create_subscription(String,"led_command",self.send_led_data,10)
    def send_led_data(self, msg: String):
        """Function to send data to the esp32. The expected message
        is a string"""
        self.get_logger().info(str(msg.data))
        #Adding a new line
        self.esp32.write((msg.data+ '\n').encode())
    
def main(args=None):
    rclpy.init(args=args) 
    node = SerialBridge()   
    rclpy.spin(node)
    rclpy.shutdown()