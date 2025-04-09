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

# moveit2.py
# HMI -> Gazebo Simulation + MoveIt!2 Environment window.

# ===== IMPORT REQUIRED COMPONENTS ===== #
# PyQt5:
from PyQt5 import QtCore, QtGui, QtWidgets, uic
from PyQt5.QtWidgets import *
# Extra:
import sys
import datetime
import rclpy
import threading

# HMI Windows:
from teachpendant import TPWindow
from programmanager import PMWindow
from objectmgmt import OMWindow

# FUNCTIONS:
from functions.envlaunch import LAUNCH_MoveIt2
from functions.envlaunch import CLOSE_MoveIt2
from functions.hmiCAM import ImgSUB

# =============================================================================== #
# CLASS -> MoveIt2Window(QWidget):

class MoveIt2Window(QWidget):

    LOG_SIGNAL = QtCore.pyqtSignal(str)

    def __init__(self, HMIWindow, LaunchWindow):

        # Initialise:
        super(MoveIt2Window, self).__init__()

        # Load the .ui file:
        uic.loadUi("../ui/moveit2.ui", self)

        # ===== VARIABLES ===== #
        self.HMI = HMIWindow
        self.LAUNCH = LaunchWindow
        
        self.PACKAGE = self.LAUNCH.PACKAGE
        self.CONFIG = self.LAUNCH.CONFIG
        
        self.ROB = self.LAUNCH.ROB
        self.EE = self.LAUNCH.EE

        self.ObjectList = []

        # ===== WIDGETS ===== #
        # Button:
        self.BackButton = self.findChild(QPushButton, "moveit2_BackButton")
        self.TPButton = self.findChild(QPushButton, "moveit2_TPButton")
        self.PMButton = self.findChild(QPushButton, "moveit2_PMButton")
        self.OMButton = self.findChild(QPushButton, "moveit2_OMButton")
        
        self.TPButton.setEnabled(False)
        self.PMButton.setEnabled(False)
        self.OMButton.setEnabled(False)

        # OutputText:
        self.PkgText = self.findChild(QLabel, "moveit2_Pkg")
        self.PkgText.setText(self.PACKAGE)
        self.CnfText = self.findChild(QLabel, "moveit2_Config")
        self.CnfText.setText(self.CONFIG)

        # CAMERA WINDOW:
        self.CAMWindow = self.findChild(QLabel, "moveit2_CAM")

        # ===== FUNCTIONS ===== #
        # Click Button:
        self.BackButton.clicked.connect(self.BACK)
        self.TPButton.clicked.connect(self.LaunchTP)
        self.PMButton.clicked.connect(self.LaunchPM)
        self.OMButton.clicked.connect(self.LaunchOM)
        # Signal:
        self.LOG_SIGNAL.connect(self.AppendLOG)

        # LOG -> Window opened:
        self.AppendLOG("MoveIt!2 window for -> " + self.PACKAGE + "/" + self.CONFIG + ".")
        self.AppendLOG("Launching Gz+Mv!2 Environment...")

        # LAUNCH:
        T1 = threading.Thread(target=self.LaunchMoveIt2, daemon=True)
        T1.start()

        # THREAD for CAMERA:
        # ROS 2 Executor:
        self.EXECUTOR = rclpy.executors.MultiThreadedExecutor()
        self.CAMnode = ImgSUB(self.CAMWindow, self.CAMWindow.width(), self.CAMWindow.height())
        self.EXECUTOR.add_node(self.CAMnode)
        # Python Thread:
        T2 = threading.Thread(target=self.EXECUTOR.spin, daemon=True)
        T2.start()

        # ===== PyQt WINDOW ===== #
        self.show()  

    def AppendLOG(self, MSG):
    
        now = datetime.datetime.now()
        self.HMI.LOG.append("(" + now.strftime('%Y-%m-%d %H:%M:%S') + ") - MoveIt!2 WINDOW")
        self.HMI.LOG.append("Message: " + MSG)
        self.HMI.LOG.append("")

    def LaunchMoveIt2(self):

        RES = LAUNCH_MoveIt2(self.PACKAGE,self.CONFIG)

        if RES:
            self.LOG_SIGNAL.emit("Gz+Mv!2 Environment successfully launched.")

            self.TPButton.setEnabled(True)
            self.PMButton.setEnabled(True)
            self.OMButton.setEnabled(True)

        else:
            self.LOG_SIGNAL.emit("ERROR launching Gz+Mv!2 Environment (TIMEOUT). Please close this window and try again.")

    def LaunchTP(self):
        
        self.hide()

        self.EXECUTOR.remove_node(self.CAMnode)

        self.HMI.HMIWindow.addWidget(TPWindow(self.HMI, self, "MoveIt!2"))

    def LaunchPM(self):
        
        self.hide()

        self.EXECUTOR.remove_node(self.CAMnode)

        self.HMI.HMIWindow.addWidget(PMWindow(self.HMI, self, "MoveIt!2"))

    def LaunchOM(self):
        
        self.hide()

        self.EXECUTOR.remove_node(self.CAMnode)

        self.HMI.HMIWindow.addWidget(OMWindow(self.HMI, self))

    # ========================================= # 

    def BACK(self):
        self.close()

    # Execute if EDIT WINDOW is CLOSED:
    def closeEvent(self, *args, **kwargs):
        
        CLOSE_MoveIt2()

        self.EXECUTOR.shutdown()
        rclpy.shutdown()

        self.HMI.HMIWindow.removeWidget(self)
        self.LAUNCH.show()

        self.AppendLOG("Window closed.")