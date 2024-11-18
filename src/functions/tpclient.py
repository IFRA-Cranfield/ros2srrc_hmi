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
import threading

# Required to include ROS2 and its components:
import rclpy
from rclpy.node import Node
from ament_index_python.packages import get_package_share_directory

# IMPORT ROS2 Custom Messages:
from ros2srrc_data.msg import Action
from ros2srrc_data.msg import Joint
from ros2srrc_data.msg import Joints
from ros2srrc_data.msg import Xyz
from ros2srrc_data.msg import Xyzypr
from ros2srrc_data.msg import Ypr
from ros2srrc_data.msg import Robpose

# IMPORT Python classes:
PATH = os.path.join(get_package_share_directory("ros2srrc_execution"), 'python')
PATH_robot = PATH + "/robot"
# ROBOT CLASS:
sys.path.append(PATH_robot)
from robot import RBT

# =============================================================================== #
# CLASS -> TPClient:

class TPClient(Node):

    def __init__(self, SIGNAL):

        super(TPClient, self).__init__("ros2srrcHMI_TPClient")
        
        # Initialise -> ROBOT and EE Clients:
        self.ROBOT = RBT()
        
        # Initialise -> SIGNAL:
        self.SIGNAL = SIGNAL
        
        # PASS PARAMETERS:
        self.PARAMS = None
        
    def RobMove_EXECUTE(self, WINDOW, TYPE, SPEED, x, y, z, qx, qy, qz, qw): 
        
        InputPose = Robpose()
        InputPose.x = x
        InputPose.y = y
        InputPose.z = z
        InputPose.qx = qx
        InputPose.qy = qy
        InputPose.qz = qz
        InputPose.qw = qw
        
        RES = self.ROBOT.RobMove_EXECUTE(TYPE, SPEED, InputPose)
        
        self.SIGNAL.emit("RobMove movement executed. RESULT -> " + RES["Message"])
        WINDOW.RobMove_RESET()