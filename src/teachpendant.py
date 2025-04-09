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

# teachpendant.py
# HMI -> Teach Pendant.

# ===== IMPORT REQUIRED COMPONENTS ===== #
# PyQt5:
from PyQt5 import QtCore, QtGui, QtWidgets, uic
from PyQt5.QtWidgets import *
# Extra:
import sys, os
import datetime, time
import rclpy
import threading

# HMI Windows:
from tp import TPMain_Window

# FUNCTIONS:
from functions.hmiCAM import ImgSUB
from functions.robstate import rsSUB

# TP SERVER + CLIENT:
from functions.tpclient import TPClient, TPServer

# =============================================================================== #
# CLASS -> TPWindow(QWidget):

class TPWindow(QWidget):

    LOG_SIGNAL = QtCore.pyqtSignal(str)
    RS_SIGNAL = QtCore.pyqtSignal(dict)

    def __init__(self, HMIWindow, MoveIt2Window, WDW):

        # Initialise:
        super(TPWindow, self).__init__()

        # Load the .ui file:
        PATH = os.path.join(os.path.expanduser('~'), 'dev_ws', 'src', 'ros2srrc_hmi')
        uic.loadUi(PATH + "/ui/teachpendant.ui", self)

        # ===== VARIABLES ===== #
        self.HMI = HMIWindow
        self.MV = MoveIt2Window
        
        self.PACKAGE = self.MV.PACKAGE
        self.CONFIG = self.MV.CONFIG
        
        self.WDW = WDW
        self.ROB = self.MV.ROB
        self.EE = self.MV.EE

        if self.WDW == "MoveIt!2":
            self.ObjectList = self.MV.ObjectList
        else:
            self.ObjectList = []

        self.EXECUTOR = self.MV.EXECUTOR

        # ===== WIDGETS ===== #
        # Button:
        self.BackButton = self.findChild(QPushButton, "tp_BackButton")

        # Output:

        self.PkgText = self.findChild(QLabel, "tp_Pkg")
        self.PkgText.setText(self.PACKAGE)
        self.CnfText = self.findChild(QLabel, "tp_Config")
        self.CnfText.setText(self.CONFIG)

        self.JS_J1 = self.findChild(QLabel, "tp_JSOutput_J1")
        self.JS_J2 = self.findChild(QLabel, "tp_JSOutput_J2")
        self.JS_J3 = self.findChild(QLabel, "tp_JSOutput_J3")
        self.JS_J4 = self.findChild(QLabel, "tp_JSOutput_J4")
        self.JS_J5 = self.findChild(QLabel, "tp_JSOutput_J5")
        self.JS_J6 = self.findChild(QLabel, "tp_JSOutput_J6")
        self.JS_J7 = self.findChild(QLabel, "tp_JSOutput_J7")

        self.EEP_x = self.findChild(QLabel, "tp_EEPOutput_x")
        self.EEP_y = self.findChild(QLabel, "tp_EEPOutput_y")
        self.EEP_z = self.findChild(QLabel, "tp_EEPOutput_z")
        self.EEP_qx = self.findChild(QLabel, "tp_EEPOutput_qx")
        self.EEP_qy = self.findChild(QLabel, "tp_EEPOutput_qy")
        self.EEP_qz = self.findChild(QLabel, "tp_EEPOutput_qz")
        self.EEP_qw = self.findChild(QLabel, "tp_EEPOutput_qw")

        # CAMERA WINDOW:
        self.CAMWindow = self.findChild(QLabel, "tp_CAM")

        # TEACHPENDANT WINDOW:
        self.TPWindow = self.findChild(QGridLayout, "tp_WINDOW")
        self.TPWindow.addWidget(TPMain_Window(self))

        # ===== FUNCTIONS ===== #
        # Click Button:
        self.BackButton.clicked.connect(self.BACK)
        # Signal:
        self.LOG_SIGNAL.connect(self.AppendLOG)
        self.RS_SIGNAL.connect(self.AppendRS)

        # LOG -> Window opened:
        self.AppendLOG("TPWindow ready for -> " + self.PACKAGE + "/" + self.CONFIG + ".")

        # CAMERA + RobotState:
        
        # RobState NODE:
        self.RSnode = rsSUB(self.RS_SIGNAL)
        self.EXECUTOR.add_node(self.RSnode)

        # CAMERA NODE:
        self.CAMnode = ImgSUB(self.CAMWindow, self.CAMWindow.width(), self.CAMWindow.height(), env=self.WDW, robot=self.MV.ROB)
        self.EXECUTOR.add_node(self.CAMnode)

        # TPServer + TPClient:
        self.TPServer = TPServer(self)
        self.EXECUTOR.add_node(self.TPServer)
        self.TPClient = TPClient()
        self.EXECUTOR.add_node(self.TPClient)

        self.ResetWindow = None

        # ===== PyQt WINDOW ===== #
        self.show()  

    def AppendLOG(self, MSG):
    
        now = datetime.datetime.now()
        self.HMI.LOG.append("(" + now.strftime('%Y-%m-%d %H:%M:%S') + ") - TP WINDOW")
        self.HMI.LOG.append("Message: " + MSG)
        self.HMI.LOG.append("")

    def AppendRS(self, RobState):
        
        # Joint States:
        self.JS_J1.setText(str(round(RobState["JointStates"]["J1"],5)))
        self.JS_J2.setText(str(round(RobState["JointStates"]["J2"],5)))
        self.JS_J3.setText(str(round(RobState["JointStates"]["J3"],5)))
        self.JS_J4.setText(str(round(RobState["JointStates"]["J4"],5)))
        self.JS_J5.setText(str(round(RobState["JointStates"]["J5"],5)))
        self.JS_J6.setText(str(round(RobState["JointStates"]["J6"],5)))
        
        if RobState["JointStates"]["J7"] is not None:
            self.JS_J7.setText(str(round(RobState["JointStates"]["J7"],5)))
        else:
            self.JS_J7.setText("N/A")

        # End-effector Pose:
        self.EEP_x.setText(str(round(RobState["EEPose"]["x"],5)))
        self.EEP_y.setText(str(round(RobState["EEPose"]["y"],5)))
        self.EEP_z.setText(str(round(RobState["EEPose"]["z"],5)))
        self.EEP_qx.setText(str(round(RobState["EEPose"]["qx"],5)))
        self.EEP_qy.setText(str(round(RobState["EEPose"]["qy"],5)))
        self.EEP_qz.setText(str(round(RobState["EEPose"]["qz"],5)))
        self.EEP_qw.setText(str(round(RobState["EEPose"]["qw"],5)))

    def RST(self, WINDOW):
        self.ResetWindow = WINDOW

    def RESET(self):
        self.ResetWindow.RESET()

    # ========================================= # 

    def BACK(self):
        self.close()

    # Execute if EDIT WINDOW is CLOSED:
    def closeEvent(self, *args, **kwargs):

        self.TPServer.CANCELtp()
        time.sleep(0.25)

        self.EXECUTOR.remove_node(self.CAMnode)
        #self.CAMnode.destroy_node()

        self.EXECUTOR.remove_node(self.RSnode) 
        #self.RSnode.destroy_node()
    
        self.EXECUTOR.remove_node(self.TPClient)
        self.EXECUTOR.remove_node(self.TPServer)
        self.TPClient.destroy_node()
        self.TPServer.destroy_node()

        self.HMI.HMIWindow.removeWidget(self)
        
        self.EXECUTOR.add_node(self.MV.CAMnode)
        self.MV.show()

        self.AppendLOG("Window closed.")