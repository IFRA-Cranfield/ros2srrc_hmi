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

# gazebo.py
# HMI -> Gazebo Simulation Environment window.

# ===== IMPORT REQUIRED COMPONENTS ===== #
# PyQt5:
from PyQt5 import QtCore, QtGui, QtWidgets, uic
from PyQt5.QtWidgets import *
from PyQt5.QtGui import QWindow


# Extra:
import sys
import datetime
import rclpy
import threading
import subprocess
import time

# FUNCTIONS:
from functions.envlaunch import LAUNCH_Gazebo
from functions.envlaunch import CLOSE_Gazebo
from functions.hmiCAM import ImgSUB

# =============================================================================== #
# CLASS -> GazeboWindow(QWidget):

class GazeboWindow(QWidget):

    LOG_SIGNAL = QtCore.pyqtSignal(str)

    def __init__(self, HMIWindow, LaunchWindow):

        # Initialise:
        super(GazeboWindow, self).__init__()

        # Load the .ui file:
        uic.loadUi("../ui/gazebo.ui", self)

        # ===== VARIABLES ===== #
        self.HMI = HMIWindow
        self.LAUNCH = LaunchWindow
        self.PACKAGE = self.LAUNCH.PACKAGE
        self.CONFIG = self.LAUNCH.CONFIG

        # ===== WIDGETS ===== #
        # Button:
        self.BackButton = self.findChild(QPushButton, "gazebo_BackButton")
        # OutputText:
        self.PkgText = self.findChild(QLabel, "gazebo_Pkg")
        self.PkgText.setText(self.PACKAGE)
        self.CnfText = self.findChild(QLabel, "gazebo_Config")
        self.CnfText.setText(self.CONFIG)

        # GZ WINDOW:
        self.GzWindow = self.findChild(QLabel, "gazebo_EMBED")

        # ===== FUNCTIONS ===== #
        # Click Button:
        self.BackButton.clicked.connect(self.BACK)
        # Signal:
        self.LOG_SIGNAL.connect(self.AppendLOG)

        # LOG -> Window opened:
        self.AppendLOG("Gazebo window for -> " + self.PACKAGE + "/" + self.CONFIG + ".")
        self.AppendLOG("Launching simulation environment...")

        # LAUNCH:
        T1 = threading.Thread(target=self.LaunchGazebo, daemon=True)
        T1.start()

        # ===== PyQt WINDOW ===== #
        self.show()  

    def AppendLOG(self, MSG):
    
        now = datetime.datetime.now()
        self.HMI.LOG.append("(" + now.strftime('%Y-%m-%d %H:%M:%S') + ") - GAZEBO WINDOW")
        self.HMI.LOG.append("Message: " + MSG)
        self.HMI.LOG.append("")

    def LaunchGazebo(self):
        RES = LAUNCH_Gazebo(self.PACKAGE, self.CONFIG)

        if RES:
            self.LOG_SIGNAL.emit("Gazebo Simulation Environment successfully launched.")
            
            time.sleep(1)

            try:
               
                win_ids = subprocess.check_output(['xdotool', 'search', '--name', "Gazebo"]).decode().split()
                valid_win_id = None  

                for win_id in win_ids:
                    win_id = int(win_id)
                    wm_class = subprocess.check_output(['xprop', '-id', str(win_id), 'WM_CLASS']).decode()
                    self.LOG_SIGNAL.emit(f"Window ID: {win_id}, WM_CLASS: {wm_class.strip()}")

                    if "gazebo" in wm_class.lower():
                        valid_win_id = win_id
                        self.LOG_SIGNAL.emit(f"Gazebo window ID: {valid_win_id}")
                        break

                if valid_win_id is None:
                    raise ValueError("No valid Gazebo window found.")

                self.valid_win_id = valid_win_id
                QtCore.QMetaObject.invokeMethod(self, "embed_gazebo_window", QtCore.Qt.QueuedConnection)

            except subprocess.CalledProcessError:
                self.LOG_SIGNAL.emit("ERROR: Failed to find Gazebo window using xdotool.")
            except ValueError as e:
                self.LOG_SIGNAL.emit(f"ERROR: {str(e)}")
            except Exception as e:
                self.LOG_SIGNAL.emit(f"ERROR: Unexpected error occurred: {str(e)}")

        else:
            self.LOG_SIGNAL.emit("ERROR launching Simulation Environment. Please close this window and try again.")

    @QtCore.pyqtSlot()
    def embed_gazebo_window(self):

        self.LOG_SIGNAL.emit("Embedding Gz Simulator window to our HMI...")

        # Detach the Gazebo window from any existing parent
        subprocess.run(['xdotool', 'windowunmap', str(self.valid_win_id)], check=True)
        self.LOG_SIGNAL.emit(f"Unmapped Gazebo window {self.valid_win_id} from its current parent.")

        # Reparent the Gazebo window to the PyQt5 application
        subprocess.run(['xdotool', 'windowreparent', str(self.valid_win_id), str(int(self.winId()))], check=True)
        self.LOG_SIGNAL.emit(f"Reparented Gazebo window {self.valid_win_id} to the application.")

        # Map the Gazebo window to make it visible
        subprocess.run(['xdotool', 'windowmap', str(self.valid_win_id)], check=True)
        self.LOG_SIGNAL.emit(f"Mapped Gazebo window {self.valid_win_id} to make it visible.")


        try:
            win = QWindow.fromWinId(self.valid_win_id)

            if not win:
                self.LOG_SIGNAL.emit("ERROR: Failed to create QWindow from valid_win_id.")
                return
            
            container = QWidget.createWindowContainer(win, self.GzWindow)
            if not container:
                self.LOG_SIGNAL.emit("ERROR: Failed to create container for Gazebo window.")
                return
            
            # Set the container to match the size of GzWindow:
            container.setParent(self.GzWindow)
            container.setGeometry(self.GzWindow.geometry())
            container.setMinimumSize(self.GzWindow.size())
            container.setMaximumSize(self.GzWindow.size())
            container.setFocusPolicy(QtCore.Qt.StrongFocus)

            # Debugging: Log geometry information
            self.LOG_SIGNAL.emit(f"GzWindow geometry: {self.GzWindow.geometry()}")
            self.LOG_SIGNAL.emit(f"Container geometry before show: {container.geometry()}")

            # Ensure the container is properly displayed
            container.show()

            # Debugging: Log final geometry
            self.LOG_SIGNAL.emit(f"Container geometry after show: {container.geometry()}")
            self.LOG_SIGNAL.emit("Gazebo window successfully embedded.")

            self.LOG_SIGNAL.emit("Gazebo window successfully embedded.")

        except subprocess.CalledProcessError as e:
            self.LOG_SIGNAL.emit(f"ERROR: Failed to reparent Gazebo window: {str(e)}")
        except Exception as e:
            self.LOG_SIGNAL.emit(f"ERROR: Failed to embed Gazebo window: {str(e)}")

    # ========================================= # 

    def BACK(self):
        self.close()

    # Execute if EDIT WINDOW is CLOSED:
    def closeEvent(self, *args, **kwargs):
        
        CLOSE_Gazebo()
        
        self.EXECUTOR.shutdown()
        rclpy.shutdown()

        self.HMI.HMIWindow.removeWidget(self)
        self.LAUNCH.show()

        self.AppendLOG("Window closed.")