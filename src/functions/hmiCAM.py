#!/usr/bin/python3
import sys
sys.dont_write_bytecode = True

# ===================================== COPYRIGHT ===================================== #
#                                                                                       #
#  IFRA (Intelligent Flexible Robotics and Assembly) Group, CRANFIELD UNIVERSITY        #
#  Created on behalf of the IFRA Group at Cranfield University, United Kingdom          #
#  E-mail: IFRA@cranfield.ac.uk                                                         #
#                                                                                       #
#  Licensed under the Apache-2.0 License.                                               #
#  You may not use this file except in compliance with the License.                     #
#  You may obtain a copy of the License at: http://www.apache.org/licenses/LICENSE-2.0  #
#                                                                                       #
#  Unless required by applicable law or agreed to in writing, software distributed      #
#  under the License is distributed on an "as-is" basis, without warranties or          #
#  conditions of any kind, either express or implied. See the License for the specific  #
#  language governing permissions and limitations under the License.                    #
#                                                                                       #
#  IFRA Group - Cranfield University                                                    #
#  AUTHORS: Mikel Bueno Viso - Mikel.Bueno-Viso@cranfield.ac.uk                         #
#           Dr. Seemal Asif  - s.asif@cranfield.ac.uk                                   #
#           Prof. Phil Webb  - p.f.webb@cranfield.ac.uk                                 #
#                                                                                       #
#  Date: November, 2024.                                                                #
#                                                                                       #
# ===================================== COPYRIGHT ===================================== #

# ======= CITE OUR WORK ======= #
# You can cite our work with the following statement:
# IFRA-Cranfield (2023) ROS 2 Sim-to-Real Robot Control. URL: https://github.com/IFRA-Cranfield/ros2_SimRealRobotControl.

# IMPORT:
import os
import rclpy
from rclpy.node import Node
# ROS2 to OpenCV -> cv_bridge:
from cv_bridge import CvBridge, CvBridgeError
# CAMERA ROS2msg:
from sensor_msgs.msg import Image
# PyQt5:
from PyQt5 import uic
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *

# RVIZcapture:
from functions.RVIZcapture import getRVIZcapture

# =============================================================================== #
# CLASS -> ImgSUB:

class ImgSUB(Node):

    def __init__(self, LABEL, WIDTH, HEIGHT, env="", robot=""):

        super().__init__("ros2srrcHMI_GzCAM_Subscriber")

        self.BRIDGE = CvBridge()

        self.LABEL = LABEL
        self.W = WIDTH
        self.H = HEIGHT
        self.ROBOT = robot
        
        if env == "bringup":
            self.imgROB()
        else:
            self.SubIMAGE = self.create_subscription(Image, "/HMI_camera/image_raw", self.CALLBACK_FN, 10)  

    def CALLBACK_FN(self, ROS2img):

        global Gz_CAM

        try:
            Gz_CAM = self.BRIDGE.imgmsg_to_cv2(ROS2img, "passthrough")
            InputIMG = Gz_CAM
            if InputIMG is not None:
                ConvertToQtFormat = QImage(InputIMG.data, InputIMG.shape[1], InputIMG.shape[0], QImage.Format_RGB888)
                Pic = ConvertToQtFormat.scaled(self.W, self.H, Qt.KeepAspectRatio)
                self.LABEL.setPixmap(QPixmap.fromImage(Pic))
            else:
                self.LABEL.setText("Could not obtain CAMERA FEED. Please check /HMI_camera/image_raw ROS 2 Topic!")

        except CvBridgeError as ERR:
            self.LABEL.setText("(cv_bridge): ERROR -> " + ERR)
            
    def imgROB(self):
        
        print(self.ROBOT)
        
        # 1. Get the path to the robot image:
        ROB_IMG_PATH = os.path.expanduser(f"~/dev_ws/src/ros2srrc_hmi/src/functions/robots/{self.ROBOT}.png")

        # 2. Check if the file exists and load the image:
        if not os.path.isfile(ROB_IMG_PATH):
            
            self.LABEL.setText("#! ROBOT IMAGE ERROR !#")
            return

        ROB_IMG = QImage(ROB_IMG_PATH).scaled(self.W, self.H, Qt.KeepAspectRatio)

        # 3. Set the image to the label:
        self.LABEL.setPixmap(QPixmap.fromImage(ROB_IMG))
        self.LABEL.setStyleSheet("background-color: white;")
        self.LABEL.setContentsMargins(0, 0, 0, 0)
        self.LABEL.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.LABEL.setMinimumSize(self.W, self.H)
        self.LABEL.setAlignment(Qt.AlignCenter)

# =============================================================================== #
# CLASS -> BrCAM: Potential solution, but discarded since it is a requirement that RVIZ needs to be open.

class BrCAM():
    
    def __init__(self, LABEL, WIDTH, HEIGHT):

        self.LABEL = LABEL
        self.WIDTH = WIDTH
        self.HEIGHT = HEIGHT

        self.RUNCamera = False

    def run(self):

        while self.RUNCamera:
            
            # 1. Get RVIZ capture:
            IMG = getRVIZcapture("RViz")
            
            # 2. Convert to QT format and display:
            if IMG is not None:
                ConvertToQtFormat = QImage(IMG.data, IMG.shape[1], IMG.shape[0], QImage.Format_RGB888)
                Pic = ConvertToQtFormat.scaled(self.WIDTH, self.HEIGHT, Qt.KeepAspectRatio)
                self.LABEL.setPixmap(QPixmap.fromImage(Pic))