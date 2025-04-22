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
import os, re
import subprocess
import time
from rclpy.node import Node
# ROS2 to OpenCV -> cv_bridge:
from cv_bridge import CvBridge, CvBridgeError
# CAMERA ROS2msg:
from sensor_msgs.msg import Image
# PyQt5:
from PyQt5.QtCore import *
from PyQt5.QtWidgets import *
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
                
# =============================================================================== #
# CLASS -> EmbedWDW:

class EmbedWDW():
    
    def __init__(self, WINDOW):

        self.WINDOW = WINDOW
        self.LOG = self.WINDOW.LOG_SIGNAL
           
        self.GAZEBO_WINDOW_ID = None
        self.RVIZ_WINDOW_ID = None
        
        self.WIDGET = self.WINDOW.EmbedWindow
        self.ID = None
        
    def getWindowID(self, NAME):
        
        try:
            
            self.LOG.emit(f"Window to embed: {NAME}")
            
            ID = None
            
            T = time.time() + 5.0
            while (ID is None) and (time.time() < T):
                
                try:
                
                    win_ids = subprocess.check_output(['xdotool', 'search', '--name', NAME]).decode().split()
                    
                    for win_id in win_ids:
                        
                        win_id = int(win_id)
                        
                        if NAME == "Gazebo":
                            wm_ident = subprocess.check_output(['xprop', '-id', str(win_id), 'WM_CLASS']).decode()
                            IDENT = "gazebo"
                        else:
                            wm_ident = subprocess.check_output(['xprop', '-id', str(win_id), 'WM_NAME']).decode()
                            IDENT = NAME
                        
                        if IDENT in wm_ident:
                            
                            ID = win_id
                            self.LOG.emit(f"Window to embed detected -> (ID,NAME):({ID},{NAME})")
                            
                            break
                        
                except subprocess.CalledProcessError:
                    None
                
            if ID is None:
                raise ValueError(f"No valid window found for -> {NAME}.")
            

            if NAME == "Gazebo":
                self.GAZEBO_WINDOW_ID = ID
                return(True)
            elif NAME == "RViz":
                self.RVIZ_WINDOW_ID = ID
                return(True)
            else:  
                return(False)   
            
        except subprocess.CalledProcessError:
            self.LOG.emit(f"ERROR: Failed to find -> {NAME} window using xdotool.")
            return(False)
        except ValueError as e:
            self.LOG.emit(f"ERROR: {str(e)}.")
            return(False)
        except Exception as e:
            self.LOG.emit(f"ERROR: Unexpected error occurred: {str(e)}.")
            return(False)
        
    def get_root_window_id(self):
        
        try:
        
            output = subprocess.check_output(['xwininfo', '-root'], text=True)
            match = re.search(r'Window id: (\S+)', output)
            if match:
                return match.group(1)
            return()
        
        except subprocess.CalledProcessError:
            self.LOG.emit(f"ERROR: Failed to get root window's ID.")
            return()
        except ValueError as e:
            self.LOG.emit(f"ERROR: {str(e)}.")
            return()
        except Exception as e:
            self.LOG.emit(f"ERROR: Unexpected error occurred: {str(e)}.")
            return()
          
    def embed(self, NAME):
        
        try:
        
            if NAME == "Gazebo":
                ID = self.GAZEBO_WINDOW_ID
            elif NAME == "RViz":
                ID = self.RVIZ_WINDOW_ID
            else:  
                self.LOG.emit(f"ERROR: fn(embed(NAME)) -> Invalid NAME: {NAME}.")    
                return() 

            # 1. LOG:
            self.LOG.emit(f"Embedding {NAME} window to our HMI...")
            
            # 2. Detach the window from any existing parent:
            subprocess.run(['xdotool', 'windowunmap', str(ID)], check=True)
            
            # 3. Reparent the window to the PyQt5 application:
            self.ID = self.WIDGET.winId()
            #self.LOG.emit(f"WIDGET ID: {str(self.ID)}, INT: {str(int(self.ID))}")
                
            subprocess.run(['xdotool', 'windowreparent', str(ID), str(int(self.ID))], check=True)
            
            # 4. Map the window to make it visible:
            #subprocess.run(['xdotool', 'windowmap', str(ID)], check=True)
            
            # REPEAT, just in case:
            subprocess.run(['xdotool', 'windowunmap', str(ID)], check=True)
            subprocess.run(['xdotool', 'windowreparent', str(ID), str(int(self.ID))], check=True)
            subprocess.run(['xdotool', 'windowmap', str(ID)], check=True)
            
            # 5. Set the window to be embedded in the PyQt5 application:
            size = self.WIDGET.size()
            W = size.width()
            H = size.height()
            subprocess.run(['xdotool', 'windowsize', str(ID), str(W), str(H)], check=True)
                
            self.LOG.emit(f"{NAME} -> Window successfully embedded.")
            
        except subprocess.CalledProcessError:
            self.LOG.emit(f"ERROR: Failed to embed -> {NAME} window using xdotool.")
            return()
        except ValueError as e:
            self.LOG.emit(f"ERROR: {str(e)}.")
            return()
        except Exception as e:
            self.LOG.emit(f"ERROR: Unexpected error occurred: {str(e)}.")
            return()
        
    def hideWDW(self, NAME):

        try:
        
            if NAME == "Gazebo":
                ID = self.GAZEBO_WINDOW_ID
            elif NAME == "RViz":
                ID = self.RVIZ_WINDOW_ID
            else:  
                self.LOG.emit(f"ERROR: fn(hide(NAME)) -> Invalid NAME: {NAME}.")    
                return() 
            
            # HIDE WINDOW:
            subprocess.run(['xdotool', 'windowunmap', str(ID)], check=True)
        
        except subprocess.CalledProcessError:
            self.LOG.emit(f"ERROR: Failed to hide -> {NAME} window using xdotool.")
            return()
        except ValueError as e:
            self.LOG.emit(f"ERROR: {str(e)}.")
            return()
        except Exception as e:
            self.LOG.emit(f"ERROR: Unexpected error occurred: {str(e)}.")
            return()
    
    def detach(self, NAME):

        try:

            if NAME == "Gazebo":
                ID = self.GAZEBO_WINDOW_ID
            elif NAME == "RViz":
                ID = self.RVIZ_WINDOW_ID
            else:  
                self.LOG.emit(f"ERROR: fn(detach(NAME)) -> Invalid NAME: {NAME}.")    
                return() 
            
            # Detach the Gazebo window from the PyQt HMI:
            self.LOG.emit(f"Detaching {NAME} window from HMI...")
            
            # Get root window's ID:
            ROOT_ID = int(self.get_root_window_id(), 16)

            # Reparent the Gazebo window back to the root window (desktop)
            subprocess.run(['xdotool', 'windowunmap', str(ID)], check=True)
            subprocess.run(['xdotool', 'windowreparent', str(ID), str(ROOT_ID)], check=True)
            time.sleep(0.1)
            
            self.LOG.emit(f"Successfully detached the {NAME} window.")

        except subprocess.CalledProcessError as e:
            self.LOG.emit(f"ERROR: Failed to detach window (ID: {ID}). {str(e)}")
            return()
        except ValueError as e:
            self.LOG.emit(f"ERROR: {str(e)}.")
            return()
        except Exception as e:
            self.LOG.emit(f"ERROR: Unexpected error occurred: {str(e)}.")
            return()