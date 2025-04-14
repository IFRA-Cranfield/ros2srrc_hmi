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

import weakref

# FUNCTIONS:
from functions.envlaunch import LAUNCH_Gazebo
from functions.envlaunch import CLOSE_Gazebo
from functions.hmiCAM import EmbedWDW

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
        self.GzWindow = self.findChild(QWidget, "gazebo_EMBED")
        self.GzLayout = QVBoxLayout(self.GzWindow)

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
        
        # EMBED WINDOW:
        self.EMBED = None

        # ===== PyQt WINDOW ===== #
        self.show()  
        
    def relaunch(self):
    
        self.PACKAGE = self.LAUNCH.PACKAGE
        self.CONFIG = self.LAUNCH.CONFIG
        
        self.PkgText.setText(self.PACKAGE)
        self.CnfText.setText(self.CONFIG)
        
        self.GzWindow = self.findChild(QWidget, "gazebo_EMBED")
        self.EMBED = EmbedWDW("Gazebo", self)
        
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
            
            self.EMBED = EmbedWDW("Gazebo", self)
            
            QtCore.QMetaObject.invokeMethod(self, "EMBED_GzWindow", QtCore.Qt.QueuedConnection)

        else:
            self.LOG_SIGNAL.emit("ERROR launching Simulation Environment. Please close this window and try again.")
            CLOSE_Gazebo()
            self.close()
          
    @QtCore.pyqtSlot()   
    def EMBED_GzWindow(self):
        
        ID_ok = self.EMBED.getWindowID()
        
        if ID_ok:
            
            time.sleep(1)
            self.EMBED.embed()        
            
        else:
            self.LOG_SIGNAL.emit("ERROR detecting the Gz Simulator's Window. Please go back and try again.")
            CLOSE_Gazebo()
            self.close()
       
    @QtCore.pyqtSlot() 
    def DETACH_GzWindow(self):
        
        self.EMBED.detach()
        CLOSE_Gazebo()

    # ========================================= # 

    def BACK(self):
        
        QtCore.QMetaObject.invokeMethod(self, "DETACH_GzWindow", QtCore.Qt.QueuedConnection)
        
        time.sleep(1.0)
        self.close()

    # Execute if EDIT WINDOW is CLOSED:
    def closeEvent(self, *args, **kwargs):
        
        rclpy.shutdown()

        self.hide()
        self.LAUNCH.show()
        
        self.AppendLOG("Window closed.")