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
        self.get_logger().info("Node Started yay...")
        self.esp32 = serial.Serial("/dev/ttyUSB0",115200)
        if(self.esp32.is_open):
            self.get_logger().info("Communication with esp32 established...")
        self.led_data_subscriber_ = self.create_subscription(String,"dart_colour", self.send_dart_colour,10)
        self.red_count = 0
        self.blue_count = 0
        self.arm_state_clean = "BUSY" #Assume busy for now
        #Provide counts for number of darts sorted
        self.blue_sorted = 0
        self.red_sorted = 0
        self.cumulocity_publisher = self.create_publisher(String, 'arm_telemetry', 1)
        self.create_timer(0.1, self.send_status)

    def send_dart_colour(self, msg: String):
        """Function to send data to the esp32. The expected message
        is a string"""
        while (self.esp32.in_waiting > 0):
                arm_state_raw = self.esp32.readline()
                self.arm_state_clean = arm_state_raw.decode('utf-8', errors = 'ignore').strip()
        if self.arm_state_clean == "BUSY":
            self.red_count = 0
            self.blue_count = 0
        elif self.arm_state_clean == "IDLE":
            if (msg.data == "red"):
                self.red_count += 1
            elif (msg.data == "blue"):
                self.blue_count += 1
        if (msg.data == "None"):
            self.red_count = 0
            self.blue_count = 0
        #Adding a new line
        if (self.red_count > 15) and self.arm_state_clean == "IDLE":
            self.esp32.write((msg.data+ '\n').encode())
            self.get_logger().info("Have sent a red dart")
            self.red_sorted = self.red_sorted + 1
            self.arm_state_clean = "BUSY"
            self.red_count = 0
            self.blue_count = 0
        elif (self.blue_count > 15) and self.arm_state_clean == "IDLE":
            self.esp32.write((msg.data+ '\n').encode())
            self.get_logger().info("Have sent a blue dart")
            self.blue_sorted_count = self.blue_sorted + 1
            self.arm_state_clean = "BUSY"
            self.red_count = 0
            self.blue_count = 0
    def send_status(self):
        status_msg = String()
        #Publishing in the format {State blue_count red_count}
        status_msg.data = self.arm_state_clean + " " + str(self.blue_sorted) + " " + str(self.red_sorted)
        self.cumulocity_publisher.publish()

    
def main(args=None):
    rclpy.init(args=args) 
    node = SerialBridge()   
    rclpy.spin(node)
    rclpy.shutdown()