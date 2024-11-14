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
import datetime
import rclpy
import threading

# Required to include ROS2 and its components:
import rclpy
from ament_index_python.packages import get_package_share_directory

# IMPORT ROS2 Custom Messages:
from ros2srrc_data.msg import Action
from ros2srrc_data.msg import Joint
from ros2srrc_data.msg import Joints
from ros2srrc_data.msg import Xyz
from ros2srrc_data.msg import Xyzypr
from ros2srrc_data.msg import Ypr
from ros2srrc_data.msg import Robpose

# IMPORT Python classes:
PATH = os.path.join(get_package_share_directory("ros2srrc_execution"), 'python')
PATH_robot = PATH + "/robot"
# ROBOT CLASS:
sys.path.append(PATH_robot)
from robot import RBT

# ===================================================================================================== #
# ===================================================================================================== #

# MAIN WINDOW:

class TPMain_Window(QWidget):

    def __init__(self, TPWindow):

        # Initialise -> ROBOT and EE Clients:
        self.ROBOT = RBT()

        # Initialise:
        super(TPMain_Window, self).__init__()

        # Load the .ui file:
        uic.loadUi("../ui/tp_main.ui", self)

        # ===== VARIABLES ===== #
        self.TP = TPWindow

        # ===== WIDGETS ===== #
        # Button:
        self.Button = self.findChild(QPushButton, "tp_main_Button")
        # Form:
        self.Form = self.findChild(QComboBox, "tp_main_FORM")

        # ===== FUNCTIONS ===== #
        # Click Button:
        self.Button.clicked.connect(self.SELECT)

        # ===== PyQt WINDOW ===== #
        self.show()  

    def SELECT(self):

        MODE = self.Form.currentText()
        self.TP.AppendLOG("TP Mode selected -> " + MODE)

        if MODE == "Robot Movement -> RobMove":
            self.TP.TPWindow.addWidget(RobMove_Window(self.TP, self))
        '''
        elif MODE == "Robot Movement -> MoveJ":
            self.TP.TPWindow.addWidget(MoveJ_Window(self.TP, self))
        elif MODE == "Robot Movement -> MoveR":
            self.TP.TPWindow.addWidget(MoveR_Window(self.TP, self))
        elif MODE == "Robot Movement -> MoveL":
            self.TP.TPWindow.addWidget(MoveL_Window(self.TP, self))
        elif MODE == "Robot Movement -> MoveROT":
            self.TP.TPWindow.addWidget(MoveROT_Window(self.TP, self))
        elif MODE == "Robot Movement -> MoveRP":
            self.TP.TPWindow.addWidget(MoveRP_Window(self.TP, self))
        elif MODE == "EE Movement -> MoveG":
            self.TP.TPWindow.addWidget(MoveG_Window(self.TP, self))
        '''

        self.hide()

# ===================================================================================================== #
# ===================================================================================================== #

# RobMove WINDOW:

class RobMove_Window(QWidget):

    def __init__(self, TPWindow, TPMainWindow):

        # Initialise:
        super(RobMove_Window, self).__init__()

        # Load the .ui file:
        uic.loadUi("../ui/tp_robmove.ui", self)

        # ===== VARIABLES ===== #
        self.TP = TPWindow
        self.TPMain = TPMainWindow

        # ===== WIDGETS ===== #
        # Button:
        self.BackButton = self.findChild(QPushButton, "tp_RobMove_BackButton")
        self.Button_PTP = self.findChild(QPushButton, "tp_RobMove_ExecuteButton_PTP")
        self.Button_LIN = self.findChild(QPushButton, "tp_RobMove_ExecuteButton_LIN")
        # Inputs:
        self.x = self.findChild(QLineEdit, "tp_RobMove_x")
        self.y = self.findChild(QLineEdit, "tp_RobMove_y")
        self.z = self.findChild(QLineEdit, "tp_RobMove_z")
        self.qx = self.findChild(QLineEdit, "tp_RobMove_qx")
        self.qy = self.findChild(QLineEdit, "tp_RobMove_qy")
        self.qz = self.findChild(QLineEdit, "tp_RobMove_qz")
        self.qw = self.findChild(QLineEdit, "tp_RobMove_qw")
        self.SPEED = self.findChild(QLineEdit, "tp_RobMove_Speed")

        # INITIALISE:
        self.RobMove_RESET()

        # ===== FUNCTIONS ===== #
        # Click Button:
        self.BackButton.clicked.connect(self.BACK)
        self.Button_PTP.clicked.connect(self.EXECUTE_PTP)
        self.Button_LIN.clicked.connect(self.EXECUTE_LIN)

        # ===== PyQt WINDOW ===== #
        self.show()  

    def EXECUTE_PTP(self):

        self.TP.AppendLOG("Executing RobMove (PTP) Robot Movement...")

        self.MODE = "PTP"
        self.Button_PTP.setEnabled(False)
        self.Button_LIN.setEnabled(False)

        T = threading.Thread(target=self.RobMove, daemon=True)
        T.start()

    def EXECUTE_LIN(self):

        self.TP.AppendLOG("Executing RobMove (LIN) Robot Movement...")

        self.MODE = "LIN"
        self.Button_PTP.setEnabled(False)
        self.Button_LIN.setEnabled(False)

        T = threading.Thread(target=self.RobMove, daemon=True)
        T.start()

    def RobMove(self):

        # 1. CHECK INPUT:
        inputCHECK = True

        # Speed:
        CHECK, SPEED = CheckFloat(self.SPEED.text())
        if (not CHECK) or (SPEED <= 0.0) or (SPEED > 1.0):
            self.TP.AppendLOG("ERROR -> SPEED must be a FLOAT with value (0,1].")
            inputCHECK = False

        # RobPose:
        CHECK, x = CheckFloat(self.x.text())
        if not CHECK:
            self.TP.AppendLOG("ERROR -> x must be a FLOAT number.")
            inputCHECK = False
        CHECK, y = CheckFloat(self.y.text())
        if not CHECK:
            self.TP.AppendLOG("ERROR -> y must be a FLOAT number.")
            inputCHECK = False
        CHECK, z = CheckFloat(self.z.text())
        if not CHECK:
            self.TP.AppendLOG("ERROR -> z must be a FLOAT number.")
            inputCHECK = False
        CHECK, qx = CheckFloat(self.qx.text())
        if not CHECK:
            self.TP.AppendLOG("ERROR -> qx must be a FLOAT number.")
            inputCHECK = False
        CHECK, qy = CheckFloat(self.qy.text())
        if not CHECK:
            self.TP.AppendLOG("ERROR -> qy must be a FLOAT number.")
            inputCHECK = False
        CHECK, qz = CheckFloat(self.qz.text())
        if not CHECK:
            self.TP.AppendLOG("ERROR -> qz must be a FLOAT number.")
            inputCHECK = False
        CHECK, qw = CheckFloat(self.qw.text())
        if not CHECK:
            self.TP.AppendLOG("ERROR -> qw must be a FLOAT number.")
            inputCHECK = False

        # 2. EXECUTE RobMove MOVEMENT:
        if inputCHECK:
            
            InputPose = Robpose()
            InputPose.x = x
            InputPose.y = y
            InputPose.z = z
            InputPose.qx = qx
            InputPose.qy = qy
            InputPose.qz = qz
            InputPose.qw = qw
            
            RES = self.TPMain.ROBOT.RobMove_EXECUTE(self.MODE, SPEED, InputPose)
            self.TP.AppendLOG("RobMove movement executed. RESULT -> " + RES["Message"])
            
        self.RobMove_RESET()

    def RobMove_RESET(self):

        self.x.setText(self.TP.EEP_x.text())
        self.y.setText(self.TP.EEP_y.text())
        self.z.setText(self.TP.EEP_z.text())
        self.qx.setText(self.TP.EEP_qx.text())
        self.qy.setText(self.TP.EEP_qy.text())
        self.qz.setText(self.TP.EEP_qz.text())
        self.qw.setText(self.TP.EEP_qw.text())
        self.SPEED.setText("0.10")

        self.Button_PTP.setEnabled(True)
        self.Button_LIN.setEnabled(True)

    # ========================================= # 

    def BACK(self):
        self.close()

    # Execute if EDIT WINDOW is CLOSED:
    def closeEvent(self, *args, **kwargs):

        self.TP.TPWindow.removeWidget(self)
        self.TPMain.show()

        self.TP.AppendLOG("RobMove closed.")

def CheckFloat(INPUT):

    try:
        VALUE = float(INPUT)
        return(True, VALUE)
    
    except ValueError:
        return(False, 0.0)