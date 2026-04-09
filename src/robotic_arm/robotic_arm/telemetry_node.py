import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import paho.mqtt.client as mqtt
import time

class CumulocityGateway(Node):
    def __init__(self):
        super().__init__('telemetry_node')
        
        # --- CONFIGURATION ---
        # Format: <tenant_id>/<username>
        self.C8Y_TENANT = "your_tenant_id"
        self.C8Y_USER = "your_username"
        self.C8Y_PASS = "your_password"
        self.C8Y_URL = "mqtt.cumulocity.com" # or your specific tenant URL
        self.CLIENT_ID = "RobotArm_001" # Unique ID for your device

        # --- MQTT SETUP ---
        self.mqtt_client = mqtt.Client(client_id=self.CLIENT_ID)
        self.mqtt_client.username_pw_set(f"{self.C8Y_TENANT}/{self.C8Y_USER}", self.C8Y_PASS)
        
        try:
            self.mqtt_client.connect(self.C8Y_URL, 1883, 60)
            self.mqtt_client.loop_start()
            self.get_logger().info(f"Connected to Cumulocity at {self.C8Y_URL}")
            
            # Initial Device Registration
            # 100, Device Name, Device Type
            self.mqtt_client.publish("s/us", f"100,{self.CLIENT_ID},ROS2_RobotArm")
            # 114, Hardware Model, Serial Number, Revision
            self.mqtt_client.publish("s/us", f"114,4DOF_Custom_Arm,SN001,V2.0")
        except Exception as e:
            self.get_logger().error(f"MQTT Connection Failed: {e}")

        # --- ROS 2 SUBSCRIPTION ---
        # Subscribing to your status string: "STATE BLUE_COUNT RED_COUNT"
        self.subscription = self.create_subscription(
            String,
            '/arm_telemetry',  # Ensure this matches your publisher topic
            self.telemetry_callback,
            10)

    def telemetry_callback(self, msg):
        try:
            # Parsing: "BUSY 5 3" -> ['BUSY', '5', '3']
            parts = msg.data.split()
            if len(parts) == 3:
                state = parts[0]
                blue_count = int(parts[1])
                red_count = int(parts[2])

                # 1. Update Robot State as an Event
                # 400, type, text
                self.mqtt_client.publish("s/us", f"400,c8y_StatusUpdate,Robot is now {state}")

                # 2. Send Measurements (Static Template 200)
                # Format: 200, fragment, series, value, unit
                self.mqtt_client.publish("s/us", f"200,SortingData,BlueBlocks,{blue_count},qty")
                self.mqtt_client.publish("s/us", f"200,SortingData,RedBlocks,{red_count},qty")
                
                self.get_logger().info(f"IoT Sync: {state} | B:{blue_count} R:{red_count}")
        except Exception as e:
            self.get_logger().warn(f"Failed to parse telemetry: {e}")

    def on_destroy(self):
        self.mqtt_client.loop_stop()
        self.mqtt_client.disconnect()
        super().on_destroy()

def main(args=None):
    rclpy.init(args=args)
    node = CumulocityGateway()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()