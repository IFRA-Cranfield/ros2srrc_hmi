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

# launch.py:
# Launch Window -> Gazebo, MoveIt!2, or Robot Bringup.

# ===== IMPORT REQUIRED COMPONENTS ===== #
# PyQt5:
from PyQt5 import uic
from PyQt5.QtWidgets import *
# Extra:
import sys
import datetime
import rclpy

# FUNCTIONS:
from functions.configcheck import CHECK

# HMI Windows:
from env import ifraHMI

# =============================================================================== #
# CLASS -> LaunchWindow(QWidget):

class LaunchWindow(QWidget):

    def __init__(self, HMIWindow):

        # Initialise:
        super(LaunchWindow, self).__init__()

        # Load the .ui file:
        uic.loadUi("../ui/launch.ui", self)

        # ===== VARIABLES ===== #
        self.HMI = HMIWindow
        
        self.PACKAGE = None
        self.CONFIG = None
        
        self.ROB = None
        self.EE = None

        self.ENV = None
        self.IP = None
        
        self.ENVWindow = None

        # ===== WIDGETS ===== #
        # Input:
        self.pkgINPUT = self.findChild(QLineEdit, "launch_pkgInput")
        # Form:
        self.configFORM = self.findChild(QComboBox, "launch_configForm")
        self.envFORM = self.findChild(QComboBox, "launch_envForm")
        # Button:
        self.pkgButton = self.findChild(QPushButton, "launch_pkgButton")
        self.rstButton = self.findChild(QPushButton, "launch_rstButton")
        self.configButton = self.findChild(QPushButton, "launch_configButton")
        self.envButton = self.findChild(QPushButton, "launch_envButton")

        # BringupWidget:
        self.BringupWidget = self.findChild(QWidget, "launch_BringupWidget")
        self.RobotIP = self.findChild(QLineEdit, "launch_RobotIP")
        self.brButton = self.findChild(QPushButton, "launch_bringupButton")

        # ===== FUNCTIONS ===== #
        # Click PUSH BUTTONS:
        self.pkgButton.clicked.connect(self.FN_SelectPkg)
        self.rstButton.clicked.connect(self.FN_Reset)
        self.configButton.clicked.connect(self.FN_SelectConfig)
        self.envButton.clicked.connect(self.FN_SelectEnv)
        self.brButton.clicked.connect(self.FN_Bringup)

        # ===== DEFAULTS ===== #
        self.FN_Reset(LOG=False)

        # LOG -> Window opened:
        now = datetime.datetime.now()
        self.HMI.LOG.append("(" + now.strftime('%Y-%m-%d %H:%M:%S') + ") - ros2srrc HMI")
        self.HMI.LOG.append("Message: HMI launched.")
        self.HMI.LOG.append("")

        # ===== PyQt WINDOW ===== #
        self.show()  

    def AppendLOG(self, MSG):
    
        now = datetime.datetime.now()
        self.HMI.LOG.append("(" + now.strftime('%Y-%m-%d %H:%M:%S') + ") - LAUNCH")
        self.HMI.LOG.append("Message: " + MSG)
        self.HMI.LOG.append("") 

    def FN_Reset(self, LOG=True):

        self.pkgINPUT.setText("")
        self.configFORM.clear()
        self.envFORM.clear()

        self.pkgButton.setEnabled(True)
        self.configButton.setEnabled(False)
        self.envButton.setEnabled(False)
        self.rstButton.setEnabled(False)

        self.BringupWidget.hide()
        self.RobotIP.clear()

        self.PACKAGE = None
        self.CONFIG = None
        
        self.ROB = None
        self.EE = None
        
        self.ENV = None
        self.IP = None
        
        self.configRES = {}

        if LOG:
            self.AppendLOG("Buttons Re-Set. Please try again.")

    def FN_SelectPkg(self):

        # CHECK if -> CONFIG:
        self.configRES = CHECK(self.pkgINPUT.text())

        if self.configRES["Success"] == False:
            self.AppendLOG(self.configRES["Message"])
        
        else: 

            self.PACKAGE = self.pkgINPUT.text()
            self.AppendLOG(self.PACKAGE + " ROS 2 Package found. Please select the cell configuration.")

            self.pkgButton.setEnabled(False)
            self.configButton.setEnabled(True)
            self.rstButton.setEnabled(True)

            for x in self.configRES["ConfigList"]:
                self.configFORM.addItem(x["Name"])

    def envSELECTION(self):

        self.envFORM.addItem("Gazebo Simulation -> VISUALIZATION")
        self.envFORM.addItem("Gazebo Simulation + MoveIt!2 Framework -> SIMULATION+CONTROL")
        self.envFORM.addItem("Robot Bringup (ABB) + MoveIt!2 Framework -> ROBOT CONTROL")
        self.envFORM.addItem("Robot Bringup (UR) + MoveIt!2 Framework -> ROBOT CONTROL")

    def FN_SelectConfig(self):

        # Get CONFIG-ID from the form:
        for x in self.configRES["ConfigList"]:
            if x["Name"] == self.configFORM.currentText():
                self.CONFIG = x["ID"]
                
                self.ROB = x["ROB"]
                self.EE = x["EE"]

        self.AppendLOG(self.CONFIG + " configuration selected.")

        # Enable next button:
        self.envSELECTION()
        self.configButton.setEnabled(False)
        self.envButton.setEnabled(True)

    def FN_SelectEnv(self):

        env = self.envFORM.currentText()

        # Get ENVIRONMENT from the form:
        if "VISUALIZATION" in env:
            self.ENV = "Gazebo"
            self.LAUNCH()
        
        elif "SIMULATION+CONTROL" in env:
            self.ENV = "MoveIt!2"
            self.LAUNCH()
        
        else:
            self.ENV = "Bringup"
            
            self.RobotIP.setText("0.0.0.0")
            self.BringupWidget.show()

    def FN_Bringup(self):

        self.IP = self.RobotIP.text()
        self.LAUNCH()

    def LAUNCH(self):

        rclpy.init(args=None)
        
        self.hide()
        
        if self.ENV == "Gazebo":
            
            if self.ENVWindow is None:
                self.ENVWindow = ifraHMI("Gazebo", self.HMI, self)
                self.HMI.HMIWindow.addWidget(self.ENVWindow)
            else:
                self.ENVWindow.relaunch("Gazebo")
                
        elif self.ENV == "MoveIt!2":
            
            if self.ENVWindow is None:
                self.ENVWindow = ifraHMI("MoveIt!2", self.HMI, self)
                self.HMI.HMIWindow.addWidget(self.ENVWindow)
            else:
                self.ENVWindow.relaunch("MoveIt!2")
        
        else:
            
            if self.ENVWindow is None:
                self.ENVWindow = ifraHMI("Bringup", self.HMI, self)
                self.HMI.HMIWindow.addWidget(self.ENVWindow)
            else:
                self.ENVWindow.relaunch("Bringup")

        self.FN_Reset(LOG=False)