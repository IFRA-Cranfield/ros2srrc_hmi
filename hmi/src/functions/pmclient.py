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

# System functions and classes:
import sys, os, yaml, time
# Required to include ROS2 and its components:
from rclpy.node import Node
from ament_index_python.packages import get_package_share_directory

# PATH -> Python Classes:
PATH = os.path.join(get_package_share_directory("ros2srrc_execution"), 'python')
PATH_EE = PATH + "/endeffector"
PATH_EEGz = PATH + "/endeffector_gz"
PATH_ROB = PATH + "/robot"

# IMPORT -> ROBOT:
sys.path.append(PATH_ROB)
from robot import RBT

# IMPORT -> EE-Gz:
sys.path.append(PATH_EEGz)
from vacuumGripper import vacuumGR
from parallelGripper import parallelGR

# IMPORT -> EE:
sys.path.append(PATH_EE)
from zimmer_abb import ZimmerGRIPPER
from schunk_abb import SchunkGRIPPER
from robotiq_ur import RobotiqGRIPPER
from vgr_abb import vgrABB

# IMPORT ROS2 Custom Messages:
from ros2srrc_data.msg import Action
from ros2srrc_data.msg import Joint
from ros2srrc_data.msg import Joints
from ros2srrc_data.msg import Xyz
from ros2srrc_data.msg import Xyzypr
from ros2srrc_data.msg import Ypr
from ros2srrc_data.msg import Robpose

# PM -> ROS 2 Service:
from ros2srrc_hmi.srv import Programmanager

# ========================================================================================= #           
# Get SEQUENCE from {program}.yaml file:
def getSEQUENCE(packageNAME, yamlNAME):

    RESULT = {}

    PATH = os.path.join(get_package_share_directory(packageNAME), 'programs')
    yamlPATH = PATH + "/" + yamlNAME

    if not os.path.exists(yamlPATH):
        RESULT["Success"] = False
        return(RESULT)
    
    # Get sequence from YAML:
    with open(yamlPATH, 'r') as YAML:
        seqYAML = yaml.safe_load(YAML)

    RESULT["Sequence"] = seqYAML["Sequence"]
    RESULT["Robot"] = seqYAML["Specifications"]["Robot"]
    RESULT["EEType"] = seqYAML["Specifications"]["EndEffector"]
    RESULT["EELink"] = seqYAML["Specifications"]["EELink"]
    RESULT["Objects"] = seqYAML["Specifications"]["Objects"]
    RESULT["Success"] = True
    
    return(RESULT)

# =============================================================================== #
# CLASS -> PMServer:

class PMServer(Node):

    def __init__(self, WINDOW):

        super().__init__('ros2srrcHMI_PMServer')                                                    
        self.srv = self.create_service(Programmanager, "ros2srrcHMI_PM", self.service_Callback) 

        # Initialise -> WINDOW:
        self.WINDOW = WINDOW

        # ROBOT + EE Clients:
        self.RobotClient = None
        self.EEClient = None

        self.CANCEL = False
        self.EXECUTING = False

    def service_Callback(self, request, response):

        self.EXECUTING = True
        
        PACKAGE = request.package
        PROGRAM = request.program

        # 1. Get SEQUENCE:
        seqRES = getSEQUENCE(PACKAGE,PROGRAM)
        SEQUENCE = seqRES["Sequence"]

        # 2. LOAD ROBOT/EE MOVEMENT PYTHON CLIENTS:
        
        # Robot:
        self.RobotClient = RBT()
        
        # End-Effector:
        if seqRES["EEType"] == "None":
            self.EEClient = None

        elif seqRES["EEType"] == "ParallelGripper":
            self.EEClient = parallelGR(seqRES["Objects"], seqRES["Robot"], seqRES["EELink"])
        
        elif seqRES["EEType"] == "VacuumGripper":
            self.EEClient = vacuumGR(seqRES["Objects"], seqRES["Robot"], seqRES["EELink"])
        
        elif seqRES["EEType"] == "EGP64/ABB":
            self.EEClient = SchunkGRIPPER()

        elif seqRES["EEType"] == "GPP5010NC/ABB":
            self.EEClient = ZimmerGRIPPER()

        elif seqRES["EEType"] == "vgr/ABB":
            self.EEClient = vgrABB()
        
        elif seqRES["EEType"] == "RobotiqHandE/UR":
            self.EEClient = RobotiqGRIPPER()

        # 3. EXECUTE:
        self.WINDOW.LOG_SIGNAL.emit("Program -> " + PACKAGE + "/" + PROGRAM + " ready. Executing...")

        # Initialise -> RES VARIABLE:
        RES = None

        # ==== EXECUTE PROGRAM, STEP BY STEP ===== #
        for x in SEQUENCE:

            if not self.CANCEL:

                self.WINDOW.LOG_SIGNAL.emit("Step N" + str(x["Step"]) + ": " + x["Name"])

                if x["Type"] == "MoveJ":

                    ACTION = Action()
                    ACTION.action = "MoveJ"
                    ACTION.speed = x["Speed"]

                    INPUT = Joints()
                    INPUT.joint1 = x["Input"]["joint1"]
                    INPUT.joint2 = x["Input"]["joint2"]
                    INPUT.joint3 = x["Input"]["joint3"]
                    INPUT.joint4 = x["Input"]["joint4"]
                    INPUT.joint5 = x["Input"]["joint5"]
                    INPUT.joint6 = x["Input"]["joint6"]
                    ACTION.movej = INPUT

                    RES = self.RobotClient.Move_EXECUTE(ACTION)

                elif x["Type"] == "MoveJ7":

                    ACTION = Action()
                    ACTION.action = "MoveJ"
                    ACTION.speed = x["Speed"]

                    INPUT = Joints()
                    INPUT.joint1 = x["Input"]["joint1"]
                    INPUT.joint2 = x["Input"]["joint2"]
                    INPUT.joint3 = x["Input"]["joint3"]
                    INPUT.joint4 = x["Input"]["joint4"]
                    INPUT.joint5 = x["Input"]["joint5"]
                    INPUT.joint6 = x["Input"]["joint6"]
                    INPUT.joint7 = x["Input"]["joint7"]
                    ACTION.movej = INPUT

                    RES = self.RobotClient.Move_EXECUTE(ACTION)

                elif x["Type"] == "MoveR":

                    ACTION = Action()
                    ACTION.action = "MoveR"
                    ACTION.speed = x["Speed"]

                    INPUT = Joint()
                    INPUT.joint = x["Input"]["joint"]
                    INPUT.value = x["Input"]["value"]
                    ACTION.mover = INPUT

                    RES = self.RobotClient.Move_EXECUTE(ACTION)

                elif x["Type"] == "MoveL":

                    ACTION = Action()
                    ACTION.action = "MoveL"
                    ACTION.speed = x["Speed"]

                    INPUT = Xyz()
                    INPUT.x = x["Input"]["x"]
                    INPUT.y = x["Input"]["y"]
                    INPUT.z = x["Input"]["z"]
                    ACTION.movel = INPUT

                    RES = self.RobotClient.Move_EXECUTE(ACTION)

                elif x["Type"] == "MoveROT":

                    ACTION = Action()
                    ACTION.action = "MoveROT"
                    ACTION.speed = x["Speed"]

                    INPUT = Ypr()
                    INPUT.pitch = x["Input"]["pitch"]
                    INPUT.yaw = x["Input"]["yaw"]
                    INPUT.roll = x["Input"]["roll"]
                    ACTION.moverot = INPUT

                    RES = self.RobotClient.Move_EXECUTE(ACTION)

                elif x["Type"] == "MoveRP":

                    ACTION = Action()
                    ACTION.action = "MoveRP"
                    ACTION.speed = x["Speed"]

                    INPUT = Xyzypr()
                    INPUT.x = x["Input"]["x"]
                    INPUT.y = x["Input"]["y"]
                    INPUT.z = x["Input"]["z"]
                    INPUT.pitch = x["Input"]["pitch"]
                    INPUT.yaw = x["Input"]["yaw"]
                    INPUT.roll = x["Input"]["roll"]
                    ACTION.moverp = INPUT

                    RES = self.RobotClient.Move_EXECUTE(ACTION)

                elif x["Type"] == "MoveG":

                    ACTION = Action()
                    ACTION.action = "MoveG"
                    ACTION.speed = x["Speed"]
                    ACTION.moveg = x["Input"]["value"]

                    RES = self.RobotClient.Move_EXECUTE(ACTION)

                elif x["Type"] == "RobMove":

                    InputPose = Robpose()
                    InputPose.x = x["Input"]["x"]
                    InputPose.y = x["Input"]["y"]
                    InputPose.z = x["Input"]["z"]
                    InputPose.qx = x["Input"]["qx"]
                    InputPose.qy = x["Input"]["qy"]
                    InputPose.qz = x["Input"]["qz"]
                    InputPose.qw = x["Input"]["qw"]

                    RES = self.RobotClient.RobMove_EXECUTE(x["Movement"], x["Speed"], InputPose)

                elif x["Type"] == "ParallelGripper":

                    if x["Action"] == "CLOSE":
                        RES = self.EEClient.CLOSE(x["Value"])
                    else:
                        RES = self.EEClient.OPEN()
                
                elif x["Type"] == "VacuumGripper":

                    if x["Action"] == "ACTIVATE":
                        RES = self.EEClient.ACTIVATE()
                    else:
                        RES = self.EEClient.DEACTIVATE()

                elif x["Type"] == "EGP64/ABB":

                    if x["Action"] == "CLOSE":
                        RES = self.EEClient.CLOSE()
                    else:
                        RES = self.EEClient.OPEN()

                elif x["Type"] == "GPP5010NC/ABB":

                    if x["Action"] == "CLOSE":
                        RES = self.EEClient.CLOSE()
                    else:
                        RES = self.EEClient.OPEN()

                elif x["Type"] == "vgr/ABB":

                    if x["Action"] == "ACTIVATE":
                        RES = self.EEClient.ACTIVATE()
                    else:
                        RES = self.EEClient.DEACTIVATE()

                elif x["Type"] == "RobotiqHandE/UR":

                    if x["Action"] == "CLOSE":
                        RES = self.EEClient.CLOSE()
                    else:
                        RES = self.EEClient.OPEN()

                else:
                    self.WINDOW.LOG_SIGNAL.emit("ERROR: ACTION TYPE -> " + x["Type"] + " unknown.")
                    self.WINDOW.LOG_SIGNAL.emit("Closing program... BYE!")
                    
                    return(self.FINISH(response))
                
                if RES["Success"] == False:
                    self.WINDOW.LOG_SIGNAL.emit("Step execution -> " + RES["Message"])
                    self.WINDOW.LOG_SIGNAL.emit("Closing program... BYE!")
                    
                    return(self.FINISH(response))

                else:
                    self.WINDOW.LOG_SIGNAL.emit("Step execution -> " + RES["Message"])
                    
                # ADD -> DELAY:
                if x["Delay"] != 0.0:
                    self.WINDOW.LOG_SIGNAL.emit("Requested a waitTime of " + str(x["Delay"]) + " seconds.")
                    time.sleep(x["Delay"])

            else:
                self.WINDOW.LOG_SIGNAL.emit("Program -> " + PACKAGE + "/" + PROGRAM + " execution  interrupted.")
                self.WINDOW.LOG_SIGNAL.emit("Closing program... BYE!")
                                            
                return(self.FINISH(response))

        # 4. FINISH:
        self.WINDOW.LOG_SIGNAL.emit("Program -> " + PACKAGE + "/" + PROGRAM + " execution successful.")
        self.WINDOW.LOG_SIGNAL.emit("Closing program... BYE!")

        return(self.FINISH(response))
    
    def CANCELPr(self):

        if self.EXECUTING:
            self.RobotClient.CANCEL()
            self.CANCEL = True
        
    def FINISH(self, response):

        self.CANCEL = False
        self.EXECUTING = False

        del self.RobotClient
        del self.EEClient

        self.RobotClient = None
        self.EEClient = None

        self.WINDOW.RESET()

        res = response
        res.result = ""
        return(res)

# =============================================================================== #
# CLASS -> PMClient:

class PMClient(Node):

    def __init__(self):

        super().__init__("ros2srrcHMI_PMClient")
        
        self.cli = self.create_client(Programmanager, "ros2srrcHMI_PM")
        self.req = Programmanager.Request()
        
    def EXECUTE(self, PACKAGE, PROGRAM): 
        
        self.req.package = PACKAGE
        self.req.program = PROGRAM

        self.future = self.cli.call_async(self.req)