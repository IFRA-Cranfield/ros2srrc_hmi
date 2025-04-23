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
#  Date: April, 2025.                                                                   #
#                                                                                       #
# ===================================== COPYRIGHT ===================================== #

# ======= CITE OUR WORK ======= #
# You can cite our work with the following statements:
# IFRA-Cranfield (2023) ROS 2 Sim-to-Real Robot Control. URL: https://github.com/IFRA-Cranfield/ros2_SimRealRobotControl.
# IFRA-Cranfield (2025) ROS 2 Sim-to-Real Robot Control (Human-Machine Interface). URL: https://github.com/IFRA-Cranfield/ros2srrc_hmi.

# ===== IMPORT REQUIRED COMPONENTS ===== #
from rclpy.node import Node
from ros2srrc_data.msg import Robpose
from sensor_msgs.msg import JointState
k = 180.0/3.14159265359

# =============================================================================== #
# CLASS -> rsSUB:

class rsSUB(Node):

    def __init__(self, SIGNAL):

        self.SIGNAL = SIGNAL

        self.RobState = {}

        self.RobState["JointStates"] = {}
        self.RobState["JointStates"]["J1"] = None
        self.RobState["JointStates"]["J2"] = None
        self.RobState["JointStates"]["J3"] = None
        self.RobState["JointStates"]["J4"] = None
        self.RobState["JointStates"]["J5"] = None
        self.RobState["JointStates"]["J6"] = None
        self.RobState["JointStates"]["J7"] = None

        self.RobState["EEPose"] = {}
        self.RobState["EEPose"]["x"] = None
        self.RobState["EEPose"]["y"] = None
        self.RobState["EEPose"]["z"] = None
        self.RobState["EEPose"]["qx"] = None
        self.RobState["EEPose"]["qy"] = None
        self.RobState["EEPose"]["qz"] = None
        self.RobState["EEPose"]["qw"] = None

        super().__init__("ros2srrcHMI_RobState_Subscriber")
        
        self.EEP = self.create_subscription(Robpose, "/Robpose", self.CALLBACK_EEP, 10)
        self.JS = self.create_subscription(JointState, "/joint_states", self.CALLBACK_JS, 10)

    def CALLBACK_EEP(self, MSG):

        self.RobState["EEPose"]["x"] = MSG.x
        self.RobState["EEPose"]["y"] = MSG.y
        self.RobState["EEPose"]["z"] = MSG.z

        self.RobState["EEPose"]["qx"] = MSG.qx
        self.RobState["EEPose"]["qy"] = MSG.qy
        self.RobState["EEPose"]["qz"] = MSG.qz
        self.RobState["EEPose"]["qw"] = MSG.qw

        self.SIGNAL.emit(self.RobState)

    # Updated (14-11-2024 for ABB, UR, KUKA and PANDA):
    def CALLBACK_JS(self, MSG):

        l = len(MSG.name)
        for j in range(l):

            if (MSG.name[j] == "shoulder_pan_joint" or MSG.name[j] == "joint_1"):
                self.RobState["JointStates"]["J1"] = MSG.position[j] * k
            if (MSG.name[j] == "shoulder_lift_joint" or MSG.name[j] == "joint_2"):
                self.RobState["JointStates"]["J2"] = MSG.position[j] * k
            if (MSG.name[j] == "elbow_joint" or MSG.name[j] == "joint_3"):
                self.RobState["JointStates"]["J3"] = MSG.position[j] * k
            if (MSG.name[j] == "wrist_1_joint" or MSG.name[j] == "joint_4"):
                self.RobState["JointStates"]["J4"] = MSG.position[j] * k
            if (MSG.name[j] == "wrist_2_joint" or MSG.name[j] == "joint_5"):
                self.RobState["JointStates"]["J5"] = MSG.position[j] * k
            if (MSG.name[j] == "wrist_3_joint" or MSG.name[j] == "joint_6"):
                self.RobState["JointStates"]["J6"] = MSG.position[j] * k
            if (MSG.name[j] == "joint_7"):
                self.RobState["JointStates"]["J7"] = MSG.position[j] * k

        self.SIGNAL.emit(self.RobState)