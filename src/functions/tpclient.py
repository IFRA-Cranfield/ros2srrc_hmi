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
import os

# Required to include ROS2 and its components:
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

# TP -> ROS 2 Service:
from ros2srrc_hmi.srv import Teachpendant

# IMPORT Python classes:
PATH = os.path.join(get_package_share_directory("ros2srrc_execution"), 'python')
PATH_robot = PATH + "/robot"
# ROBOT CLASS:
sys.path.append(PATH_robot)
from robot import RBT

# GetEEClient Function:
from functions.getEE import getEEClient

# =============================================================================== #
# CLASS -> TPServer:

class TPServer(Node):

    def __init__(self, WINDOW):

        super().__init__('ros2srrcHMI_TPServer')                                                    
        self.srv = self.create_service(Teachpendant, "ros2srrcHMI_TP", self.service_Callback)   

        # Initialise -> WINDOW:
        self.WINDOW = WINDOW

        # Initialise ros2srrc PYTHON CLIENTS:
        
        # Robot:
        self.ROBOT = RBT()   
        
        # End Effector:
        if len(self.WINDOW.ObjectList) == 0:
            self.EndEffector = getEEClient(self.WINDOW.ROB, self.WINDOW.EE, self.WINDOW.ENV, None)
        else:
            self.EndEffector = getEEClient(self.WINDOW.ROB, self.WINDOW.EE, self.WINDOW.ENV, self.WINDOW.ObjectList)

        self.EXECUTING = False

    def initEE(self):
        del self.EndEffector
        if len(self.WINDOW.ObjectList) == 0:
            self.EndEffector = getEEClient(self.WINDOW.ROB, self.WINDOW.EE, self.WINDOW.ENV, None)
        else:
            self.EndEffector = getEEClient(self.WINDOW.ROB, self.WINDOW.EE, self.WINDOW.ENV, self.WINDOW.ObjectList)

    def service_Callback(self, request, response):

        self.EXECUTING = True
        
        # MOVE:
        if request.type == "Move":

            ACTION = Action()
            ACTION.speed = request.speed

            if request.action == "MoveJ":

                ACTION.action = "MoveJ"
                ACTION.movej = request.movej
                RES = self.ROBOT.Move_EXECUTE(ACTION)

                self.WINDOW.LOG_SIGNAL.emit(RES["Message"])
                self.WINDOW.RESET()

            elif request.action == "MoveL":

                ACTION.action = "MoveL"
                ACTION.movel = request.movel
                RES = self.ROBOT.Move_EXECUTE(ACTION)

                self.WINDOW.LOG_SIGNAL.emit(RES["Message"])
                self.WINDOW.RESET()
            
            elif request.action == "MoveR":

                ACTION.action = "MoveR"
                ACTION.mover = request.mover
                RES = self.ROBOT.Move_EXECUTE(ACTION)

                self.WINDOW.LOG_SIGNAL.emit(RES["Message"])
                self.WINDOW.RESET()

            elif request.action == "MoveROT":

                ACTION.action = "MoveROT"
                ACTION.moverot = request.moverot
                RES = self.ROBOT.Move_EXECUTE(ACTION)

                self.WINDOW.LOG_SIGNAL.emit(RES["Message"])
                self.WINDOW.RESET()

            elif request.action == "MoveRP":

                ACTION.action = "MoveRP"
                ACTION.moverp = request.moverp
                RES = self.ROBOT.Move_EXECUTE(ACTION)

                self.WINDOW.LOG_SIGNAL.emit(RES["Message"])
                self.WINDOW.RESET()

            elif request.action == "MoveG":

                ACTION.action = "MoveG"
                ACTION.moveg = request.moveg
                RES = self.ROBOT.Move_EXECUTE(ACTION)
                
                self.WINDOW.LOG_SIGNAL.emit(RES["Message"])
                self.WINDOW.RESET()

            else:
                response.result = "ERROR: Move action execution requested but action type not properly defined."
                return(response)

        # ROBMOVE:
        elif request.type == "RobMove":

            if request.action == "PTP":
                ACTION = "PTP"

            elif request.action == "LIN":
                ACTION = "LIN"

            else:
                response.result = "ERROR: RobMove action execution requested but type (PTP/LIN) not properly defined."
                return(response)

            RES = self.ROBOT.RobMove_EXECUTE(ACTION, request.speed, request.robmove)

            self.WINDOW.LOG_SIGNAL.emit(RES["Message"])
            self.WINDOW.RESET()

        # END-EFFECTOR EXECUTIONS:
        elif request.type == "ParallelGripper":

            if request.action == "CLOSE":
                RES = self.EndEffector.CLOSE(request.moveg)
            else:
                RES = self.EndEffector.OPEN()

            self.WINDOW.LOG_SIGNAL.emit(RES["Message"])
            self.WINDOW.RESET()

        elif request.type == "VacuumGripper":

            if request.action == "ACTIVATE":
                RES = self.EndEffector.ACTIVATE()
            else:
                RES = self.EndEffector.DEACTIVATE()

            self.WINDOW.LOG_SIGNAL.emit(RES["Message"])
            self.WINDOW.RESET()

        elif request.type == "EGP64/ABB":

            if request.action == "CLOSE":
                RES = self.EndEffector.CLOSE()
            else:
                RES = self.EndEffector.OPEN()

            self.WINDOW.LOG_SIGNAL.emit(RES["Message"])
            self.WINDOW.RESET()

        elif request.type == "GPP5010NC/ABB":

            if request.action == "CLOSE":
                RES = self.EndEffector.CLOSE()
            else:
                RES = self.EndEffector.OPEN()

            self.WINDOW.LOG_SIGNAL.emit(RES["Message"])
            self.WINDOW.RESET()

        elif request.type == "vgr/ABB":

            if request.action == "ACTIVATE":
                RES = self.EndEffector.ACTIVATE()
            else:
                RES = self.EndEffector.DEACTIVATE()

            self.WINDOW.LOG_SIGNAL.emit(RES["Message"])
            self.WINDOW.RESET()

        elif request.type == "RobotiqHandE/UR":

            if request.action == "CLOSE":
                RES = self.EndEffector.CLOSE()
            else:
                RES = self.EndEffector.OPEN()

            self.WINDOW.LOG_SIGNAL.emit(RES["Message"])
            self.WINDOW.RESET()

        # ELSE -> ERROR:
        else:
            response.result = "ERROR: Action type (Move/Robmove) not properly defined."
            self.EXECUTING = False
            return(response)

        response.result = RES["Message"]
        self.EXECUTING = False
        return(response)
        
    def CANCELtp(self):

        if self.EXECUTING:
            self.ROBOT.CANCEL()
            self.EXECUTING = False

# =============================================================================== #
# CLASS -> TPClient:

class TPClient(Node):

    def __init__(self):

        super().__init__("ros2srrcHMI_TPClient")
        
        self.cli = self.create_client(Teachpendant, "ros2srrcHMI_TP")
        self.req = Teachpendant.Request()
        
    def RobMove_EXECUTE(self, TYPE, SPEED, x, y, z, qx, qy, qz, qw): 
        
        InputPose = Robpose()
        InputPose.x = x
        InputPose.y = y
        InputPose.z = z
        InputPose.qx = qx
        InputPose.qy = qy
        InputPose.qz = qz
        InputPose.qw = qw
        
        self.req.type = "RobMove"
        self.req.action = TYPE
        self.req.speed = SPEED
        self.req.robmove = InputPose

        self.future = self.cli.call_async(self.req)

    def MoveJ_EXECUTE(self, SPEED, J1, J2, J3, J4, J5, J6, J7):

        Input = Joints()
        Input.joint1 = J1
        Input.joint2 = J2
        Input.joint3 = J3
        Input.joint4 = J4
        Input.joint5 = J5
        Input.joint6 = J6
        Input.joint7 = J7

        self.req.type = "Move"
        self.req.action = "MoveJ"
        self.req.speed = SPEED
        self.req.movej = Input

        self.future = self.cli.call_async(self.req)

    def MoveR_EXECUTE(self, SPEED, JOINT, VALUE):

        Input = Joint()

        Input.joint = JOINT
        Input.value = VALUE

        self.req.type = "Move"
        self.req.action = "MoveR"
        self.req.speed = SPEED
        self.req.mover = Input

        self.future = self.cli.call_async(self.req)

    def MoveL_EXECUTE(self, SPEED, x, y, z):

        Input = Xyz()

        Input.x = x
        Input.y = y
        Input.z = z

        self.req.type = "Move"
        self.req.action = "MoveL"
        self.req.speed = SPEED
        self.req.movel = Input

        self.future = self.cli.call_async(self.req)

    def MoveROT_EXECUTE(self, SPEED, yaw, pitch, roll):

        Input = Ypr()

        Input.yaw = yaw
        Input.pitch = pitch
        Input.roll = roll

        self.req.type = "Move"
        self.req.action = "MoveROT"
        self.req.speed = SPEED
        self.req.moverot = Input

        self.future = self.cli.call_async(self.req)

    def MoveRP_EXECUTE(self, SPEED, x, y, z, yaw, pitch, roll):

        Input = Xyzypr()

        Input.x = x
        Input.y = y
        Input.z = z

        Input.yaw = yaw
        Input.pitch = pitch
        Input.roll = roll

        self.req.type = "Move"
        self.req.action = "MoveRP"
        self.req.speed = SPEED
        self.req.moverp = Input

        self.future = self.cli.call_async(self.req)

    def MoveG_EXECUTE(self, VALUE):

        self.req.type = "Move"
        self.req.action = "MoveG"
        self.req.speed = 1.0
        self.req.moveg = VALUE

        self.future = self.cli.call_async(self.req)

    def PG_EXECUTE(self, ACTION, VALUE):

        self.req.type = "ParallelGripper"
        self.req.action = ACTION
        
        if ACTION == "CLOSE":
            self.req.moveg = VALUE

        self.future = self.cli.call_async(self.req)

    def VG_EXECUTE(self, ACTION):

        self.req.type = "VacuumGripper"
        self.req.action = ACTION
        self.future = self.cli.call_async(self.req)

    def SCHUNK_ABB_EXECUTE(self, ACTION):

        self.req.type = "EGP64/ABB"
        self.req.action = ACTION
        self.future = self.cli.call_async(self.req)

    def ZIMMER_ABB_EXECUTE(self, ACTION):

        self.req.type = "GPP5010NC/ABB"
        self.req.action = ACTION
        self.future = self.cli.call_async(self.req)

    def VGR_ABB_EXECUTE(self, ACTION):

        self.req.type = "vgr/ABB"
        self.req.action = ACTION
        self.future = self.cli.call_async(self.req)

    def ROBOTIQ_UR_EXECUTE(self, ACTION):

        self.req.type = "RobotiqHandE/UR"
        self.req.action = ACTION
        self.future = self.cli.call_async(self.req)