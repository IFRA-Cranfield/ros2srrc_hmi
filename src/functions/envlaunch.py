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
import os, subprocess, time
import rclpy
from rclpy.node import Node
from rcl_interfaces.msg import Log

# GLOBAL VARIABLES:
GzLAUNCH_COMPLETE = False
MvLAUNCH_COMPLETE = False

# ================================================================ #
# Function that minimises a window with a given keyword:
def minimiseWDW(keyword):
    try:
        win_ids = subprocess.check_output(['xdotool', 'search', '--name', keyword]).decode().split()
        for win_id in win_ids:
            subprocess.call(['xdotool', 'windowminimize', win_id])
    except subprocess.CalledProcessError:
        print(f"No window found with keyword: {keyword}")

# ================================================================ #
# CLASS -> LaunchSUB:

class LaunchSUB(Node):

    def __init__(self):
        
        # Declare NODE:
        super().__init__("ros2srrcHMI_LaunchSUB")

        # Declare SUBSCRIBER:
        self.subscription = self.create_subscription(
            Log,                                                                                              
            "rosout",                                                        
            self.sub_callback,                                          
            10)                                                               
        self.subscription 
    
    def sub_callback(self, MSG):

        global GzLAUNCH_COMPLETE
        global MvLAUNCH_COMPLETE
    
        ROSout_msg = str(MSG.msg)
        
        if "Loaded gazebo_ros2_control" in ROSout_msg:
            GzLAUNCH_COMPLETE = True

        if "Service response received for initialization" in ROSout_msg:
            MvLAUNCH_COMPLETE = True

# ================================================================ #
# FUNCTIONS -> LAUNCH ENVIRONMENTS:

def LAUNCH_Gazebo(PACKAGE,CONFIG):

    SUBNode = LaunchSUB()
    global GzLAUNCH_COMPLETE

    CMD = "gnome-terminal -- ros2 launch ros2srrc_launch simulation.launch.py package:=" + PACKAGE + " config:=" + CONFIG + " hmi:=True"
    
    PROCESS = subprocess.Popen(CMD, shell=True)
    GzLAUNCH_COMPLETE = False
    
    # Wait for 1 second to allow the terminal to open, and minimize it:
    time.sleep(1.0)
    minimiseWDW("Terminal")

    T = time.time()

    while (time.time() < T + 30.0):
        
        rclpy.spin_once(SUBNode)
        
        if GzLAUNCH_COMPLETE:
            
            # SUCCESS:
            SUBNode.destroy_node()
            del SUBNode
            return(True)

    # NO SUCCESS:
    SUBNode.destroy_node()
    del SUBNode
    return(False)

def CLOSE_Gazebo():

    os.system("pkill -f gzclient")  
    os.system("pkill -f gzserver")  
    os.system("pkill -f robot_state_publisher")  
    os.system("pkill -f static_transform_publisher") 
    os.system("pkill -f ros2") 

def LAUNCH_MoveIt2(PACKAGE,CONFIG):

    SUBNode = LaunchSUB()
    global MvLAUNCH_COMPLETE

    CMD = "gnome-terminal -- ros2 launch ros2srrc_launch moveit2.launch.py package:=" + PACKAGE + " config:=" + CONFIG + " hmi:=True"
    
    PROCESS = subprocess.Popen(CMD, shell=True)
    MvLAUNCH_COMPLETE = False
    
    # Wait for 1 second to allow the terminal to open, and minimize it:
    time.sleep(1.0)
    minimiseWDW("Terminal")

    T = time.time()

    while (time.time() < T + 30.0):
        
        rclpy.spin_once(SUBNode)
        
        if MvLAUNCH_COMPLETE:
            
            # SUCCESS:
            SUBNode.destroy_node()
            del SUBNode
            return(True)

    # NO SUCCESS:
    SUBNode.destroy_node()
    del SUBNode
    return(False)

def CLOSE_MoveIt2():

    os.system("pkill -f gzclient")  
    os.system("pkill -f gzserver")  
    os.system("pkill -f robot_state_publisher")  
    os.system("pkill -f static_transform_publisher") 
    os.system("pkill -f move_group") 
    os.system("pkill -f move") 
    os.system("pkill -f robmove") 
    os.system("pkill -f robpose")
    os.system("pkill -f rviz2") 
    os.system("pkill -f ros2") 

def LAUNCH_BringupABB(PACKAGE,CONFIG,IP):

    SUBNode = LaunchSUB()
    global MvLAUNCH_COMPLETE

    CMD = "gnome-terminal -- ros2 launch ros2srrc_launch bringup_abb.launch.py package:=" + PACKAGE + " config:=" + CONFIG + " robot_ip:=" + IP + " hmi:=True"
    
    PROCESS = subprocess.Popen(CMD, shell=True)
    MvLAUNCH_COMPLETE = False
    
    # Wait for 1 second to allow the terminal to open, and minimize it:
    time.sleep(1.0)
    minimiseWDW("Terminal")

    T = time.time()

    while (time.time() < T + 30.0):
        
        rclpy.spin_once(SUBNode)
        
        if MvLAUNCH_COMPLETE:
            
            # SUCCESS:
            SUBNode.destroy_node()
            del SUBNode
            return(True)

    # NO SUCCESS:
    SUBNode.destroy_node()
    del SUBNode
    return(False)

def LAUNCH_BringupUR(PACKAGE,CONFIG,IP):

    SUBNode = LaunchSUB()
    global MvLAUNCH_COMPLETE

    CMD = "gnome-terminal -- ros2 launch ros2srrc_launch bringup_ur.launch.py package:=" + PACKAGE + " config:=" + CONFIG + " robot_ip:=" + IP + " hmi:=True"
    
    PROCESS = subprocess.Popen(CMD, shell=True)
    MvLAUNCH_COMPLETE = False
    
    # Wait for 1 second to allow the terminal to open, and minimize it:
    time.sleep(1.0)
    minimiseWDW("Terminal")

    T = time.time()

    while (time.time() < T + 30.0):
        
        rclpy.spin_once(SUBNode)
        
        if MvLAUNCH_COMPLETE:
            
            # SUCCESS:
            SUBNode.destroy_node()
            del SUBNode
            return(True)

    # NO SUCCESS:
    SUBNode.destroy_node()
    del SUBNode
    return(False)

def CLOSE_Bringup():

    os.system("pkill -f ros2_control_node")  
    os.system("pkill -f robot_state_publisher")  
    os.system("pkill -f static_transform_publisher") 
    os.system("pkill -f move_group") 
    os.system("pkill -f move") 
    os.system("pkill -f robmove") 
    os.system("pkill -f robpose")
    os.system("pkill -f rviz2") 
    os.system("pkill -f ros2") 