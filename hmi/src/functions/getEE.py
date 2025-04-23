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
import sys, os
from ament_index_python.packages import get_package_share_directory

# PATH -> Python Classes:
PATH = os.path.join(get_package_share_directory("ros2srrc_execution"), 'python')
PATH_EE = PATH + "/endeffector"
PATH_EEGz = PATH + "/endeffector_gz"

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

def LoadEEForm(EE, WDW):

    RES = []

    if EE == "egp64":

        if WDW == "MoveIt!2":

            RES.append("End Effector -> MoveG")
            RES.append("End Effector -> Parallel Gripper")

        else:

            RES.append("End Effector -> Schunk Gripper (ABB)")

    elif EE == "ls_vgr" or EE == "ls_vgr_amrc":

        if WDW == "MoveIt!2":

            RES.append("End Effector -> Vacuum Gripper")

        else:

            RES.append("End Effector -> Vacuum Gripper (ABB)")

    elif EE == "gpp5010nc":

        if WDW == "MoveIt!2":

            RES.append("End Effector -> MoveG")
            RES.append("End Effector -> Parallel Gripper")

        else:

            RES.append("End Effector -> Zimmer GPP5010nc Gripper (ABB)")

    elif EE == "robotiq_2f85" or EE == "robotiq_hande":

        if WDW == "MoveIt!2":

            RES.append("End Effector -> MoveG")
            RES.append("End Effector -> Parallel Gripper")

        else:

            RES.append("End Effector -> Robotiq Gripper (UR)")

    else:
        None

    return(RES)

def getEEClient(ROB, EE, WDW, OBJECTS):

    CLIENT = None
    EELink = "EE_" + EE

    if EE == "egp64":

        if WDW == "MoveIt!2":

            CLIENT = parallelGR(OBJECTS, ROB, EELink)

        else:

            CLIENT = SchunkGRIPPER()

    elif EE == "ls_vgr" or EE == "ls_vgr_amrc":

        if WDW == "MoveIt!2":

            CLIENT = vacuumGR(OBJECTS, ROB, EELink)

        else:

            CLIENT = vgrABB()

    elif EE == "gpp5010nc":

        if WDW == "MoveIt!2":

            CLIENT = parallelGR(OBJECTS, ROB, EELink)

        else:

            CLIENT = ZimmerGRIPPER()

    elif EE == "robotiq_2f85" or EE == "robotiq_hande":

        if WDW == "MoveIt!2":

            CLIENT = parallelGR(OBJECTS, ROB, EELink)

        else:

            CLIENT = RobotiqGRIPPER()

    else:
        CLIENT = None

    return(CLIENT)