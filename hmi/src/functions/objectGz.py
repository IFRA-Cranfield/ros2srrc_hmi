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

# System:
import os
import xacro

# ROS2:
import rclpy
from rclpy.node import Node
from ament_index_python.packages import get_package_share_directory

# ROS2 MSG/SRV/ACTION:
from gazebo_msgs.srv import SpawnEntity
from gazebo_msgs.srv import DeleteEntity

# ========================================================================================= #
# ServiceClient (SPAWN/DELETE ROBOT + OBJECT):

class EntityClient(Node):

    def __init__(self, WINDOW):
        
        self.WINDOW = WINDOW

        # Initialise ROS2 Node:
        super().__init__('ros2srrcHMI_EntityClient')

        # Create ROS2 Service Clients:
        self.cli_SPAWN = self.create_client(SpawnEntity, "/spawn_entity")  
        self.cli_DELETE = self.create_client(DeleteEntity, "/delete_entity") 

        # Declare REQUEST variable (of CUSTOM DATA type):
        self.req_SPAWN = SpawnEntity.Request()  
        self.req_DELETE = DeleteEntity.Request()

    def spawn_REQUEST(self, PACKAGE, NAME, x, y, z, qx, qy, qz, qw):
    
        # LOAD URDF of OBJECT:
        urdf_file_path = os.path.join(get_package_share_directory(PACKAGE), 'urdf', 'objects', NAME + ".urdf")
        xacro_file = xacro.process_file(urdf_file_path, mappings={"name": NAME})
        
        # ARGUMENTS:
        self.req_SPAWN.name = NAME
        self.req_SPAWN.xml = xacro_file.toxml()
        self.req_SPAWN.initial_pose.position.x = x
        self.req_SPAWN.initial_pose.position.y = y
        self.req_SPAWN.initial_pose.position.z = z
        self.req_SPAWN.initial_pose.orientation.x = qx
        self.req_SPAWN.initial_pose.orientation.y = qy
        self.req_SPAWN.initial_pose.orientation.z = qz
        self.req_SPAWN.initial_pose.orientation.w = qw

        # Assign RESULT value (future):
        self.future_SPAWN = self.cli_SPAWN.call_async(self.req_SPAWN)

    def delete_REQUEST(self, NAME):

        self.req_DELETE.name = NAME
        self.future_DELETE = self.cli_DELETE.call_async(self.req_DELETE)
        
    def SPAWN(self, PACKAGE, NAME, x, y, z, qx, qy, qz, qw):

        self.WINDOW.LOG_SIGNAL.emit("Spawning " + NAME + ".urdf object to Gazebo simulation environment...")
        self.spawn_REQUEST(PACKAGE, NAME, x, y, z, qx, qy, qz, qw)
        
        while rclpy.ok():
            rclpy.spin_once(self)
            
            if self.future_SPAWN.done():
                try:
                    spawnRES = self.future_SPAWN.result()
                except Exception as exc:
                    self.WINDOW.LOG_SIGNAL.emit("/SpawnEntity ROS2 Service call failed. ERROR: " + str(exc))
                else:
                    self.WINDOW.LOG_SIGNAL.emit("/SpawnEntity RESULT: " + str(spawnRES.status_message))

                    if ("already exists") in str(spawnRES.status_message):
                        None
                    else:
                        # ADD -> SPAWNED OBJECT TO ObjectList:
                        self.WINDOW.ObjectList.append(NAME)

                break

        self.WINDOW.RESET()
    
    def DELETE(self, NAME):
        
        self.WINDOW.LOG_SIGNAL.emit("Deleting " + NAME + ".urdf object from Gazebo simulation environment...")
        self.delete_REQUEST(NAME)
        
        while rclpy.ok():
            rclpy.spin_once(self)
            
            if self.future_DELETE.done():
                try:
                    deleteRES = self.future_DELETE.result()
                except Exception as exc:
                    self.WINDOW.LOG_SIGNAL.emit("/DeleteEntity ROS2 Service call failed. ERROR: " + str(exc))
                else:
                    self.WINDOW.LOG_SIGNAL.emit("/DeleteEntity RESULT: " + str(deleteRES.status_message))

                    
                    if ("does not exist") in str(deleteRES.status_message):
                        None
                    else:
                        # REMOVE -> DELETED OBJECT FROM ObjectList:
                        self.WINDOW.ObjectList.remove(NAME)

                break
            
        self.WINDOW.RESET()