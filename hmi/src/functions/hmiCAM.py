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
import re
import subprocess
import time

# PyQt5:
from PyQt5.QtCore import *
from PyQt5.QtWidgets import *
from PyQt5.QtGui import *
                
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