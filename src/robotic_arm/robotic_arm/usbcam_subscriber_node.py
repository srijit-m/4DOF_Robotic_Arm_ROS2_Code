import rclpy  # Import the ROS 2 Python client library
from rclpy.node import Node  # Import the Node class from ROS 2
import cv2  # Import OpenCV for computer vision tasks
from cv_bridge import CvBridge  # Import CvBridge to convert between ROS and OpenCV images
from sensor_msgs.msg import Image  # Import the Image message type from sensor_msgs
import numpy as np
from PIL import Image as PIL_Image
from std_msgs.msg import String

class CameraSubNode(Node):
     def __init__(self):
        super().__init__('usbcam_sub_node')  # Initialize the Node with the name 'webcam_node'
        #Make colour publisher as string
        self.colour_pub = self.create_publisher(String, "dart_colour", 10)
        self.cam_subscriber_subscriber_ = self.create_subscription(Image, 'usbcam_image', self.cam_callback, 10)
        self.bridge = CvBridge() #Will need this to convert back to a cv image
        self.blue = [255, 0, 0]
        self.red_dart = [0, 0, 255]
     
     def cam_callback(self, msg):
         #self.get_logger().info("Message received :)")
         dart_msg = String()
         cv_img = self.bridge.imgmsg_to_cv2(msg)
         #Now convert the cv image to hsv
         hsvImage = cv2.cvtColor(cv_img, cv2.COLOR_BGR2HSV)
         lowerLimit, upperLimit = self.get_limits(self.blue)
         mask_blue = cv2.inRange(hsvImage, lowerLimit, upperLimit)
         mask_blue = cv2.medianBlur(mask_blue, 5) #Remove Noise
         mask_red = self.check_nerf_dart(hsvImage)
         cv_img_blue_new, bx, by = self.get_centre(cv_img.copy(), mask_blue)
         cv_img_red_new, rx, ry = self.get_centre(cv_img.copy(), mask_red)
         if cv_img_blue_new is not False:
            if (bx < 85 or by < 85):
                dart_msg.data = "None"
            else:
                dart_msg.data = "blue"
            self.colour_pub.publish(dart_msg)
            cv2.imshow('Image', cv_img_blue_new)
            cv2.waitKey(1)        
         elif cv_img_red_new is not False:
            if (rx < 85 or ry < 85):
                dart_msg.data = "None"
            else:
                dart_msg.data = "red"
            self.colour_pub.publish(dart_msg)
            cv2.imshow('Image', cv_img_red_new) 
            cv2.waitKey(1)
         else:
            dart_msg.data = "None"
            self.colour_pub.publish_message(dart_msg)
            cv2.imshow('Image', cv_img)
            cv2.waitKey(1)
         
     def cam_callback_red_dart(self, msg):
         #self.get_logger().info("Message received :)")
        cv_img = self.bridge.imgmsg_to_cv2(msg)
        #Now convert the cv image to hsv
        hsvImage = cv2.cvtColor(cv_img, cv2.COLOR_BGR2HSV)
        mask = self.check_nerf_dart(hsvImage)
        cv_img_new = self.get_centre(cv_img, mask)
        if (type(cv_img_new) != bool):
          cv2.imshow('Image', cv_img_new)
        else:
          cv2.imshow('Image', cv_img)
        cv2.waitKey(1)
      
     def get_limits(self, colour):
         c = np.uint8([[colour]])
         hsvC = cv2.cvtColor(c, cv2.COLOR_BGR2HSV)
         hue = hsvC[0,0,0]
         lowerLimit = np.array([max(0, hue - 10), 100, 70], dtype=np.uint8)
         upperLimit = np.array([min(179, hue + 10), 255, 255], dtype=np.uint8)

         return lowerLimit, upperLimit 
     def check_nerf_dart(self, hsvImage):
        mask1 = cv2.inRange(hsvImage, np.array([0, 100, 50]), np.array([10, 255, 255]))
        mask2 = cv2.inRange(hsvImage, np.array([160, 100, 50]), np.array([179, 255, 255]))
        full_mask = cv2.bitwise_or(mask1, mask2)
        mask = cv2.medianBlur(full_mask, 5) #Remove Noise
        return mask
     def get_centre(self, cv_img, mask):
         contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
         if contours:
            # 2. Find the largest blob (likely your dart)
            largest_contour = max(contours, key=cv2.contourArea)
            
            # 3. Get the bounding box coordinates
            # x, y = top-left corner; w, h = width and height
            x, y, w, h = cv2.boundingRect(largest_contour)
            
            # 4. Optional: Minimum area filter (e.g., 500 pixels) 
            # This prevents the arm from chasing tiny red specks on the wood
            if cv2.contourArea(largest_contour) > 500:
                x1, y1, x2, y2 = x, y, x + w, y + h
                cv_img = cv2.rectangle(cv_img, (x1, y1), (x2, y2), (0, 255, 0), 5)
                
                # Calculate center for your 20-frame sampling
                cx = x + w // 2
                cy = y + h // 2
                self.get_logger().info(f"Dart Center: {cx}, {cy}")
                return cv_img, cx, cy
            else:
                return False, 0, 0
         else:
             return False, 0, 0  

def main(args = None):
    rclpy.init(args = args)
    node = CameraSubNode()
    #This keeps the node alive
    rclpy.spin(node)
    rclpy.shutdown()



        
