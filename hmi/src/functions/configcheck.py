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
from ament_index_python.packages import get_package_share_directory, PackageNotFoundError
import yaml, os

def CHECK(pkg):

    RESULT = {}
    RESULT["Success"] = False
    RESULT["Message"] = ""
    RESULT["ConfigList"] = []

    # Check if package exists:
    try:
        PKG_PATH = get_package_share_directory(pkg + "_gazebo")
    except PackageNotFoundError:
        RESULT["Message"] = "ROS 2 Package not found."
        return(RESULT)
    except ValueError:
        RESULT["Message"] = "ROS 2 Package not valid."
        return(RESULT)
    
    # Check if configurations.yaml exists:
    YAML_PATH = PKG_PATH + "/config/configurations.yaml"
    if not os.path.exists(YAML_PATH):
        RESULT["Message"] = "The defined ROS 2 Package does not have a config/configurations.yaml file."
        return(RESULT)

    # GET -> CONFIGURAIONS:
    with open(YAML_PATH, 'r') as YAML:
        cYAML = yaml.safe_load(YAML)

    configLIST = []
    for x in cYAML["Configurations"]:

        config = {}
        config["ID"] = x["ID"]
        config["Name"] = x["Name"]
        config["EE"] = x["ee"]
        config["ROB"] = x["rob"]

        configLIST.append(config)

    RESULT["ConfigList"] = configLIST
    RESULT["Success"] = True
    return(RESULT)

def CHECKPrograms(pkg):

    RESULT = {}
    RESULT["Success"] = False
    RESULT["Message"] = ""
    RESULT["ProgramList"] = None

    # Check if package exists:
    try:
        PKG_PATH = get_package_share_directory(pkg)
    except PackageNotFoundError:
        RESULT["Message"] = "ROS 2 Package not found."
        return(RESULT)
    except ValueError:
        RESULT["Message"] = "ROS 2 Package not valid."
        return(RESULT)
    
    # Check if /programs folder exists:
    PR_PATH = PKG_PATH + "/programs"
    if not os.path.exists(PR_PATH):
        RESULT["Message"] = "The defined ROS 2 Package does not have a /programs folder."
        return(RESULT)
    
    # Get list of files:
    FILES = [f for f in os.listdir(PR_PATH) if os.path.isfile(os.path.join(PR_PATH, f))]

    # Get PROGRAMS:
    PROGRAMS = []
    for f in FILES:
        if ".yaml" in f:
            PROGRAMS.append(f)
    
    if len(PROGRAMS) > 0:

        RESULT["Success"] = True
        RESULT["Message"] = "Programs found inside the " + pkg + " ROS 2 Package."
        RESULT["ProgramList"] = PROGRAMS
        return(RESULT)
    
def CHECKObjects(pkg):

    RESULT = {}
    RESULT["Success"] = False
    RESULT["Message"] = ""
    RESULT["ObjectList"] = None

    # Check if package exists:
    try:
        PKG_PATH = get_package_share_directory(pkg)
    except PackageNotFoundError:
        RESULT["Message"] = "ROS 2 Package not found."
        return(RESULT)
    except ValueError:
        RESULT["Message"] = "ROS 2 Package not valid."
        return(RESULT)
    
    # Check if /urdf/objects folder exists:
    PR_PATH = PKG_PATH + "/urdf/objects"
    if not os.path.exists(PR_PATH):
        RESULT["Message"] = "The defined ROS 2 Package does not have a /urdf/objects folder."
        return(RESULT)
    
    # Get list of files:
    FILES = [f for f in os.listdir(PR_PATH) if os.path.isfile(os.path.join(PR_PATH, f))]

    # Get OBJECTS:
    OBJECTS = []
    for f in FILES:
        if ".urdf" in f:
            OBJECTS.append(f)
    
    if len(OBJECTS) > 0:

        RESULT["Success"] = True
        RESULT["Message"] = "Objects found inside the " + pkg + " ROS 2 Package."
        RESULT["ObjectList"] = OBJECTS
        return(RESULT)
    
    else:

        RESULT["Message"] = "No objects found inside the " + pkg + " ROS 2 Package."
        return(RESULT)