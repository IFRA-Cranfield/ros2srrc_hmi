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
import sys

# EEForm:
from functions.getEE import LoadEEForm

# ===================================================================================================== #
# ===================================================================================================== #

# MAIN WINDOW:

class TPMain_Window(QWidget):

    def __init__(self, TPWindow):

        # Initialise:
        super(TPMain_Window, self).__init__()

        # Load the .ui file:
        uic.loadUi("../ui/tp_main.ui", self)

        # ===== VARIABLES ===== #
        self.TP = TPWindow

        self.WDW = self.TP.WDW
        self.ROB = self.TP.ROB
        self.EE = self.TP.EE

        # ===== WIDGETS ===== #
        # Button:
        self.Button = self.findChild(QPushButton, "tp_main_Button")
        # Form:
        self.Form = self.findChild(QComboBox, "tp_main_FORM")

        OPTIONS = LoadEEForm(self.EE,self.WDW)
        for x in OPTIONS:
            self.Form.addItem(x)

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
        
        elif MODE == "End Effector -> MoveG":
            self.TP.TPWindow.addWidget(MoveG_Window(self.TP, self))

        elif MODE == "End Effector -> Parallel Gripper":
            self.TP.TPWindow.addWidget(PG_Window(self.TP, self))
        elif MODE == "End Effector -> Vacuum Gripper":
            self.TP.TPWindow.addWidget(VG_Window(self.TP, self))
        
        elif MODE == "End Effector -> Schunk Gripper (ABB)":
            self.TP.TPWindow.addWidget(Schunk_Window(self.TP, self))
        elif MODE == "End Effector -> Vacuum Gripper (ABB)":
            self.TP.TPWindow.addWidget(VGR_Window(self.TP, self))
        elif MODE == "End Effector -> Zimmer GPP5010nc Gripper (ABB)":
            self.TP.TPWindow.addWidget(Zimmer_Window(self.TP, self))
        elif MODE == "End Effector -> Robotiq Gripper (UR)":
            self.TP.TPWindow.addWidget(Robotiq_Window(self.TP, self))

        self.hide()

    def CancelTP(self, WINDOW):

        self.TP.TPServer.CANCELtp()
        WINDOW.RESET()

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

        self.TP.RST(self)

        # ===== WIDGETS ===== #
        # Button:
        self.BackButton = self.findChild(QPushButton, "tp_RobMove_BackButton")
        self.Button_PTP = self.findChild(QPushButton, "tp_RobMove_ExecuteButton_PTP")
        self.Button_LIN = self.findChild(QPushButton, "tp_RobMove_ExecuteButton_LIN")
        self.CancelButton = self.findChild(QPushButton, "tp_RobMove_CancelButton")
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
        self.RESET()

        # ===== FUNCTIONS ===== #
        # Click Button:
        self.BackButton.clicked.connect(self.BACK)
        self.Button_PTP.clicked.connect(self.EXECUTE_PTP)
        self.Button_LIN.clicked.connect(self.EXECUTE_LIN)
        self.CancelButton.clicked.connect(lambda: self.TPMain.CancelTP(self))

        # ===== PyQt WINDOW ===== #
        self.show()  

    def EXECUTE_PTP(self):

        self.TP.AppendLOG("Executing RobMove (PTP) Robot Movement...")

        self.MODE = "PTP"
        self.Button_PTP.setEnabled(False)
        self.Button_LIN.setEnabled(False)
        self.CancelButton.setEnabled(True)

        self.RobMove()

    def EXECUTE_LIN(self):

        self.TP.AppendLOG("Executing RobMove (LIN) Robot Movement...")

        self.MODE = "LIN"
        self.Button_PTP.setEnabled(False)
        self.Button_LIN.setEnabled(False)
        self.CancelButton.setEnabled(True)

        self.RobMove()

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
            self.TP.TPClient.RobMove_EXECUTE(TYPE=self.MODE, SPEED=SPEED, x=x, y=y, z=z, qx=qx, qy=qy, qz=qz, qw=qw)
        else:
            self.RESET()

    def RESET(self):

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
        self.CancelButton.setEnabled(False)

    # ========================================= # 

    def BACK(self):
        self.close()

    # Execute if EDIT WINDOW is CLOSED:
    def closeEvent(self, *args, **kwargs):

        self.TP.TPServer.CANCELtp()

        self.TP.TPWindow.removeWidget(self)
        self.TPMain.show()

        self.TP.AppendLOG("RobMove window closed.")

# ===================================================================================================== #
# ===================================================================================================== #

# MoveJ WINDOW:

class MoveJ_Window(QWidget):

    def __init__(self, TPWindow, TPMainWindow):

        # Initialise:
        super(MoveJ_Window, self).__init__()

        # Load the .ui file:
        uic.loadUi("../ui/tp_movej.ui", self)

        # ===== VARIABLES ===== #
        self.TP = TPWindow
        self.TPMain = TPMainWindow

        self.TP.RST(self)

        # ===== WIDGETS ===== #
        # Button:
        self.BackButton = self.findChild(QPushButton, "tp_MoveJ_BackButton")
        self.ExecuteButton = self.findChild(QPushButton, "tp_MoveJ_ExecuteButton")
        self.CancelButton = self.findChild(QPushButton, "tp_MoveJ_CancelButton")
        # Inputs:
        self.J1 = self.findChild(QLineEdit, "tp_MoveJ_J1")
        self.J2 = self.findChild(QLineEdit, "tp_MoveJ_J2")
        self.J3 = self.findChild(QLineEdit, "tp_MoveJ_J3")
        self.J4 = self.findChild(QLineEdit, "tp_MoveJ_J4")
        self.J5 = self.findChild(QLineEdit, "tp_MoveJ_J5")
        self.J6 = self.findChild(QLineEdit, "tp_MoveJ_J6")
        self.J7 = self.findChild(QLineEdit, "tp_MoveJ_J7")
        self.SPEED = self.findChild(QLineEdit, "tp_MoveJ_Speed")

        # INITIALISE:
        self.RESET()

        # ===== FUNCTIONS ===== #
        # Click Button:
        self.BackButton.clicked.connect(self.BACK)
        self.ExecuteButton.clicked.connect(self.Execute_MoveJ)
        self.CancelButton.clicked.connect(lambda: self.TPMain.CancelTP(self))

        # ===== PyQt WINDOW ===== #
        self.show()  

    def Execute_MoveJ(self):

        # 0. INIT:
        self.TP.AppendLOG("Executing MoveJ Robot Movement...")
        self.ExecuteButton.setEnabled(False)
        self.CancelButton.setEnabled(True)

        # 1. CHECK INPUT:
        inputCHECK = True

        # Speed:
        CHECK, SPEED = CheckFloat(self.SPEED.text())
        if (not CHECK) or (SPEED <= 0.0) or (SPEED > 1.0):
            self.TP.AppendLOG("ERROR -> SPEED must be a FLOAT with value (0,1].")
            inputCHECK = False

        # MoveJ:
        CHECK, J1 = CheckFloat(self.J1.text())
        if not CHECK:
            self.TP.AppendLOG("ERROR -> J1 must be a FLOAT number.")
            inputCHECK = False
        CHECK, J2 = CheckFloat(self.J2.text())
        if not CHECK:
            self.TP.AppendLOG("ERROR -> J2 must be a FLOAT number.")
            inputCHECK = False
        CHECK, J3 = CheckFloat(self.J3.text())
        if not CHECK:
            self.TP.AppendLOG("ERROR -> J3 must be a FLOAT number.")
            inputCHECK = False
        CHECK, J4 = CheckFloat(self.J4.text())
        if not CHECK:
            self.TP.AppendLOG("ERROR -> J4 must be a FLOAT number.")
            inputCHECK = False
        CHECK, J5 = CheckFloat(self.J5.text())
        if not CHECK:
            self.TP.AppendLOG("ERROR -> J5 must be a FLOAT number.")
            inputCHECK = False
        CHECK, J6 = CheckFloat(self.J6.text())
        if not CHECK:
            self.TP.AppendLOG("ERROR -> J6 must be a FLOAT number.")
            inputCHECK = False
        
        if self.J7.text() != "N/A":
            
            CHECK, J7 = CheckFloat(self.J7.text())
            if not CHECK:
                self.TP.AppendLOG("ERROR -> J7 must be a FLOAT number.")
                inputCHECK = False
        
        else:

            J7 = 0.0

        # 2. EXECUTE MoveJ MOVEMENT:
        if inputCHECK:
            self.TP.TPClient.MoveJ_EXECUTE(SPEED, J1, J2, J3, J4, J5, J6, J7)
        else:
            self.RESET()

    def RESET(self):

        self.J1.setText(self.TP.JS_J1.text())
        self.J2.setText(self.TP.JS_J2.text())
        self.J3.setText(self.TP.JS_J3.text())
        self.J4.setText(self.TP.JS_J4.text())
        self.J5.setText(self.TP.JS_J5.text())
        self.J6.setText(self.TP.JS_J6.text())
        self.J7.setText(self.TP.JS_J7.text())
        self.SPEED.setText("0.10")

        self.ExecuteButton.setEnabled(True)
        self.CancelButton.setEnabled(False)

    # ========================================= # 

    def BACK(self):
        self.close()

    # Execute if EDIT WINDOW is CLOSED:
    def closeEvent(self, *args, **kwargs):

        self.TP.TPServer.CANCELtp()

        self.TP.TPWindow.removeWidget(self)
        self.TPMain.show()

        self.TP.AppendLOG("MoveJ window closed.")

# ===================================================================================================== #
# ===================================================================================================== #

# MoveR WINDOW:

class MoveR_Window(QWidget):

    def __init__(self, TPWindow, TPMainWindow):

        # Initialise:
        super(MoveR_Window, self).__init__()

        # Load the .ui file:
        uic.loadUi("../ui/tp_mover.ui", self)

        # ===== VARIABLES ===== #
        self.TP = TPWindow
        self.TPMain = TPMainWindow

        self.TP.RST(self)

        # ===== WIDGETS ===== #
        # Button:
        self.BackButton = self.findChild(QPushButton, "tp_MoveR_BackButton")
        self.ExecuteButton = self.findChild(QPushButton, "tp_MoveR_ExecuteButton")
        self.CancelButton = self.findChild(QPushButton, "tp_MoveR_CancelButton")
        # Inputs:
        self.JOINT = self.findChild(QComboBox, "tp_MoveR_Joint")
        self.VALUE = self.findChild(QLineEdit, "tp_MoveR_Value")
        self.SPEED = self.findChild(QLineEdit, "tp_MoveR_Speed")

        # INITIALISE:
        self.RESET()

        # ===== FUNCTIONS ===== #
        # Click Button:
        self.BackButton.clicked.connect(self.BACK)
        self.ExecuteButton.clicked.connect(self.Execute_MoveR)
        self.CancelButton.clicked.connect(lambda: self.TPMain.CancelTP(self))

        # ===== PyQt WINDOW ===== #
        self.show()  

    def Execute_MoveR(self):

        # 0. INIT:
        self.TP.AppendLOG("Executing MoveR Robot Movement...")
        self.ExecuteButton.setEnabled(False)
        self.CancelButton.setEnabled(True)

        # 1. CHECK INPUT:
        inputCHECK = True

        # Speed:
        CHECK, SPEED = CheckFloat(self.SPEED.text())
        if (not CHECK) or (SPEED <= 0.0) or (SPEED > 1.0):
            self.TP.AppendLOG("ERROR -> SPEED must be a FLOAT with value (0,1].")
            inputCHECK = False

        # MoveR:
        CHECK, VALUE = CheckFloat(self.VALUE.text())
        if not CHECK:
            self.TP.AppendLOG("ERROR -> JointValue (deg) must be a FLOAT number.")
            inputCHECK = False

        # 2. EXECUTE MoveR MOVEMENT:
        if inputCHECK:
            self.TP.TPClient.MoveR_EXECUTE(SPEED, self.JOINT.currentText(), VALUE)
        else:
            self.RESET()

    def RESET(self):

        self.VALUE.setText("0.0")
        self.SPEED.setText("0.10")

        self.ExecuteButton.setEnabled(True)
        self.CancelButton.setEnabled(False)

    # ========================================= # 

    def BACK(self):
        self.close()

    # Execute if EDIT WINDOW is CLOSED:
    def closeEvent(self, *args, **kwargs):

        self.TP.TPServer.CANCELtp()

        self.TP.TPWindow.removeWidget(self)
        self.TPMain.show()

        self.TP.AppendLOG("MoveR window closed.")

# ===================================================================================================== #
# ===================================================================================================== #

# MoveL WINDOW:

class MoveL_Window(QWidget):

    def __init__(self, TPWindow, TPMainWindow):

        # Initialise:
        super(MoveL_Window, self).__init__()

        # Load the .ui file:
        uic.loadUi("../ui/tp_movel.ui", self)

        # ===== VARIABLES ===== #
        self.TP = TPWindow
        self.TPMain = TPMainWindow

        self.TP.RST(self)

        # ===== WIDGETS ===== #
        # Button:
        self.BackButton = self.findChild(QPushButton, "tp_MoveL_BackButton")
        self.ExecuteButton = self.findChild(QPushButton, "tp_MoveL_ExecuteButton")
        self.CancelButton = self.findChild(QPushButton, "tp_MoveL_CancelButton")
        # Inputs:
        self.x = self.findChild(QLineEdit, "tp_MoveL_x")
        self.y = self.findChild(QLineEdit, "tp_MoveL_y")
        self.z = self.findChild(QLineEdit, "tp_MoveL_z")
        self.SPEED = self.findChild(QLineEdit, "tp_MoveL_Speed")

        # INITIALISE:
        self.RESET()

        # ===== FUNCTIONS ===== #
        # Click Button:
        self.BackButton.clicked.connect(self.BACK)
        self.ExecuteButton.clicked.connect(self.Execute_MoveL)
        self.CancelButton.clicked.connect(lambda: self.TPMain.CancelTP(self))

        # ===== PyQt WINDOW ===== #
        self.show()  

    def Execute_MoveL(self):

        # 0. INIT:
        self.TP.AppendLOG("Executing MoveL Robot Movement...")
        self.ExecuteButton.setEnabled(False)
        self.CancelButton.setEnabled(True)

        # 1. CHECK INPUT:
        inputCHECK = True

        # Speed:
        CHECK, SPEED = CheckFloat(self.SPEED.text())
        if (not CHECK) or (SPEED <= 0.0) or (SPEED > 1.0):
            self.TP.AppendLOG("ERROR -> SPEED must be a FLOAT with value (0,1].")
            inputCHECK = False

        # MoveL:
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

        # 2. EXECUTE MoveL MOVEMENT:
        if inputCHECK:
            self.TP.TPClient.MoveL_EXECUTE(SPEED, x, y, z)
        else:
            self.RESET()

    def RESET(self):

        self.x.setText("0.0")
        self.y.setText("0.0")
        self.z.setText("0.0")
        self.SPEED.setText("0.10")

        self.ExecuteButton.setEnabled(True)
        self.CancelButton.setEnabled(False)

    # ========================================= # 

    def BACK(self):
        self.close()

    # Execute if EDIT WINDOW is CLOSED:
    def closeEvent(self, *args, **kwargs):

        self.TP.TPServer.CANCELtp()

        self.TP.TPWindow.removeWidget(self)
        self.TPMain.show()

        self.TP.AppendLOG("MoveL window closed.")

# ===================================================================================================== #
# ===================================================================================================== #

# MoveROT WINDOW:

class MoveROT_Window(QWidget):

    def __init__(self, TPWindow, TPMainWindow):

        # Initialise:
        super(MoveROT_Window, self).__init__()

        # Load the .ui file:
        uic.loadUi("../ui/tp_moverot.ui", self)

        # ===== VARIABLES ===== #
        self.TP = TPWindow
        self.TPMain = TPMainWindow

        self.TP.RST(self)

        # ===== WIDGETS ===== #
        # Button:
        self.BackButton = self.findChild(QPushButton, "tp_MoveROT_BackButton")
        self.ExecuteButton = self.findChild(QPushButton, "tp_MoveROT_ExecuteButton")
        self.CancelButton = self.findChild(QPushButton, "tp_MoveROT_CancelButton")
        # Inputs:
        self.yaw = self.findChild(QLineEdit, "tp_MoveROT_yaw")
        self.pitch = self.findChild(QLineEdit, "tp_MoveROT_pitch")
        self.roll = self.findChild(QLineEdit, "tp_MoveROT_roll")
        self.SPEED = self.findChild(QLineEdit, "tp_MoveROT_Speed")

        # INITIALISE:
        self.RESET()

        # ===== FUNCTIONS ===== #
        # Click Button:
        self.BackButton.clicked.connect(self.BACK)
        self.ExecuteButton.clicked.connect(self.Execute_MoveROT)
        self.CancelButton.clicked.connect(lambda: self.TPMain.CancelTP(self))

        # ===== PyQt WINDOW ===== #
        self.show()  

    def Execute_MoveROT(self):

        # 0. INIT:
        self.TP.AppendLOG("Executing MoveROT Robot Movement...")
        self.ExecuteButton.setEnabled(False)
        self.CancelButton.setEnabled(True)

        # 1. CHECK INPUT:
        inputCHECK = True

        # Speed:
        CHECK, SPEED = CheckFloat(self.SPEED.text())
        if (not CHECK) or (SPEED <= 0.0) or (SPEED > 1.0):
            self.TP.AppendLOG("ERROR -> SPEED must be a FLOAT with value (0,1].")
            inputCHECK = False

        # MoveROT:
        CHECK, yaw = CheckFloat(self.yaw.text())
        if not CHECK:
            self.TP.AppendLOG("ERROR -> yaw must be a FLOAT number.")
            inputCHECK = False
        CHECK, pitch = CheckFloat(self.pitch.text())
        if not CHECK:
            self.TP.AppendLOG("ERROR -> pitch must be a FLOAT number.")
            inputCHECK = False
        CHECK, roll = CheckFloat(self.roll.text())
        if not CHECK:
            self.TP.AppendLOG("ERROR -> roll must be a FLOAT number.")
            inputCHECK = False

        # 2. EXECUTE MoveROT MOVEMENT:
        if inputCHECK:
            self.TP.TPClient.MoveROT_EXECUTE(SPEED, yaw, pitch, roll)
        else:
            self.RESET()

    def RESET(self):

        self.yaw.setText("0.0")
        self.pitch.setText("0.0")
        self.roll.setText("0.0")
        self.SPEED.setText("0.10")

        self.ExecuteButton.setEnabled(True)
        self.CancelButton.setEnabled(False)

    # ========================================= # 

    def BACK(self):
        self.close()

    # Execute if EDIT WINDOW is CLOSED:
    def closeEvent(self, *args, **kwargs):

        self.TP.TPServer.CANCELtp()

        self.TP.TPWindow.removeWidget(self)
        self.TPMain.show()

        self.TP.AppendLOG("MoveROT window closed.")

# ===================================================================================================== #
# ===================================================================================================== #

# MoveRP WINDOW:

class MoveRP_Window(QWidget):

    def __init__(self, TPWindow, TPMainWindow):

        # Initialise:
        super(MoveRP_Window, self).__init__()

        # Load the .ui file:
        uic.loadUi("../ui/tp_moverp.ui", self)

        # ===== VARIABLES ===== #
        self.TP = TPWindow
        self.TPMain = TPMainWindow

        self.TP.RST(self)

        # ===== WIDGETS ===== #
        # Button:
        self.BackButton = self.findChild(QPushButton, "tp_MoveRP_BackButton")
        self.ExecuteButton = self.findChild(QPushButton, "tp_MoveRP_ExecuteButton")
        self.CancelButton = self.findChild(QPushButton, "tp_MoveRP_CancelButton")
        # Inputs:
        self.x = self.findChild(QLineEdit, "tp_MoveRP_x")
        self.y = self.findChild(QLineEdit, "tp_MoveRP_y")
        self.z = self.findChild(QLineEdit, "tp_MoveRP_z")

        self.yaw = self.findChild(QLineEdit, "tp_MoveRP_yaw")
        self.pitch = self.findChild(QLineEdit, "tp_MoveRP_pitch")
        self.roll = self.findChild(QLineEdit, "tp_MoveRP_roll")

        self.SPEED = self.findChild(QLineEdit, "tp_MoveRP_Speed")

        # INITIALISE:
        self.RESET()

        # ===== FUNCTIONS ===== #
        # Click Button:
        self.BackButton.clicked.connect(self.BACK)
        self.ExecuteButton.clicked.connect(self.Execute_MoveRP)
        self.CancelButton.clicked.connect(lambda: self.TPMain.CancelTP(self))

        # ===== PyQt WINDOW ===== #
        self.show()  

    def Execute_MoveRP(self):

        # 0. INIT:
        self.TP.AppendLOG("Executing MoveRP Robot Movement...")
        self.ExecuteButton.setEnabled(False)
        self.CancelButton.setEnabled(True)

        # 1. CHECK INPUT:
        inputCHECK = True

        # Speed:
        CHECK, SPEED = CheckFloat(self.SPEED.text())
        if (not CHECK) or (SPEED <= 0.0) or (SPEED > 1.0):
            self.TP.AppendLOG("ERROR -> SPEED must be a FLOAT with value (0,1].")
            inputCHECK = False

        # MoveRP:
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
        CHECK, yaw = CheckFloat(self.yaw.text())
        if not CHECK:
            self.TP.AppendLOG("ERROR -> yaw must be a FLOAT number.")
            inputCHECK = False
        CHECK, pitch = CheckFloat(self.pitch.text())
        if not CHECK:
            self.TP.AppendLOG("ERROR -> pitch must be a FLOAT number.")
            inputCHECK = False
        CHECK, roll = CheckFloat(self.roll.text())
        if not CHECK:
            self.TP.AppendLOG("ERROR -> roll must be a FLOAT number.")
            inputCHECK = False

        # 2. EXECUTE MoveRP MOVEMENT:
        if inputCHECK:
            self.TP.TPClient.MoveRP_EXECUTE(SPEED, x, y, z, yaw, pitch, roll)
        else:
            self.RESET()

    def RESET(self):

        self.x.setText("0.0")
        self.y.setText("0.0")
        self.z.setText("0.0")

        self.yaw.setText("0.0")
        self.pitch.setText("0.0")
        self.roll.setText("0.0")

        self.SPEED.setText("0.10")

        self.ExecuteButton.setEnabled(True)
        self.CancelButton.setEnabled(False)

    # ========================================= # 

    def BACK(self):
        self.close()

    # Execute if EDIT WINDOW is CLOSED:
    def closeEvent(self, *args, **kwargs):

        self.TP.TPServer.CANCELtp()

        self.TP.TPWindow.removeWidget(self)
        self.TPMain.show()

        self.TP.AppendLOG("MoveRP window closed.")

# ===================================================================================================== #
# ===================================================================================================== #

# MoveG WINDOW:

class MoveG_Window(QWidget):

    def __init__(self, TPWindow, TPMainWindow):

        # Initialise:
        super(MoveG_Window, self).__init__()

        # Load the .ui file:
        uic.loadUi("../ui/tp_moveg.ui", self)

        # ===== VARIABLES ===== #
        self.TP = TPWindow
        self.TPMain = TPMainWindow

        self.TP.RST(self)

        # ===== WIDGETS ===== #
        # Button:
        self.BackButton = self.findChild(QPushButton, "tp_MoveG_BackButton")
        self.ExecuteButton = self.findChild(QPushButton, "tp_MoveG_ExecuteButton")
        # Inputs:
        self.SLIDER = self.findChild(QSlider, "tp_MoveG_slider")
        self.ThresholdValue = self.findChild(QLabel, "tp_MoveG_sliderVAL")

        # INITIALISE:
        self.RESET()

        # ===== FUNCTIONS ===== #
        # Click Button:
        self.BackButton.clicked.connect(self.BACK)
        self.ExecuteButton.clicked.connect(self.Execute_MoveG)
        # QSlider:
        self.SLIDER.setMinimum(0)
        self.SLIDER.setMaximum(100)
        self.SLIDER.setSingleStep(1)
        self.SLIDER.valueChanged.connect(self.FN_SliderChange)

        # ===== PyQt WINDOW ===== #
        self.show()  

    def FN_SliderChange(self):
        
        self.Threshold = self.SLIDER.value()
        self.ThresholdValue.setText(str(self.Threshold) + "%")

    def Execute_MoveG(self):

        # INIT:
        self.TP.AppendLOG("Executing MoveG Robot Movement...")
        self.ExecuteButton.setEnabled(False)

        # EXECUTE MoveG MOVEMENT:
        self.TP.TPClient.MoveG_EXECUTE(float(self.SLIDER.value()))

    def RESET(self):
        self.ExecuteButton.setEnabled(True)

    # ========================================= # 

    def BACK(self):
        self.close()

    # Execute if EDIT WINDOW is CLOSED:
    def closeEvent(self, *args, **kwargs):

        self.TP.TPServer.CANCELtp()

        self.TP.TPWindow.removeWidget(self)
        self.TPMain.show()

        self.TP.AppendLOG("MoveG window closed.")

# ===================================================================================================== #
# ===================================================================================================== #

# PG WINDOW:

class PG_Window(QWidget):

    def __init__(self, TPWindow, TPMainWindow):

        # Initialise:
        super(PG_Window, self).__init__()

        # Load the .ui file:
        uic.loadUi("../ui/tp_pg.ui", self)

        # ===== VARIABLES ===== #
        self.TP = TPWindow
        self.TPMain = TPMainWindow

        self.TP.RST(self)

        # ===== WIDGETS ===== #
        # Button:
        self.BackButton = self.findChild(QPushButton, "tp_pg_BackButton")
        self.CloseButton = self.findChild(QPushButton, "tp_pg_CloseButton")
        self.OpenButton = self.findChild(QPushButton, "tp_pg_OpenButton")
        # Inputs:
        self.SLIDER = self.findChild(QSlider, "tp_pg_slider")
        self.ThresholdValue = self.findChild(QLabel, "tp_pg_sliderVAL")

        # INITIALISE:
        self.RESET()

        # ===== FUNCTIONS ===== #
        # Click Button:
        self.BackButton.clicked.connect(self.BACK)
        self.CloseButton.clicked.connect(self.Execute_PGClose)
        self.OpenButton.clicked.connect(self.Execute_PGOpen)
        # QSlider:
        self.SLIDER.setMinimum(0)
        self.SLIDER.setMaximum(100)
        self.SLIDER.setSingleStep(1)
        self.SLIDER.valueChanged.connect(self.FN_SliderChange)

        # ===== PyQt WINDOW ===== #
        self.show()  

    def FN_SliderChange(self):
        
        self.Threshold = self.SLIDER.value()
        self.ThresholdValue.setText(str(self.Threshold) + "%")

    def Execute_PGClose(self):

        # INIT:
        self.TP.AppendLOG("Executing PG-Close...")
        self.CloseButton.setEnabled(False)
        self.OpenButton.setEnabled(False)

        # EXECUTE:
        self.TP.TPClient.PG_EXECUTE("CLOSE", float(self.SLIDER.value()))

    def Execute_PGOpen(self):

        # INIT:
        self.TP.AppendLOG("Executing PG-Open...")
        self.CloseButton.setEnabled(False)
        self.OpenButton.setEnabled(False)

        # EXECUTE:
        self.TP.TPClient.PG_EXECUTE("OPEN", 0.0)

    def RESET(self):
        self.CloseButton.setEnabled(True)
        self.OpenButton.setEnabled(True)

    # ========================================= # 

    def BACK(self):
        self.close()

    # Execute if EDIT WINDOW is CLOSED:
    def closeEvent(self, *args, **kwargs):

        self.TP.TPServer.CANCELtp()

        self.TP.TPWindow.removeWidget(self)
        self.TPMain.show()

        self.TP.AppendLOG("PG window closed.")

# ===================================================================================================== #
# ===================================================================================================== #

# ===================================================================================================== #
# ===================================================================================================== #

# VG WINDOW:

class VG_Window(QWidget):

    def __init__(self, TPWindow, TPMainWindow):

        # Initialise:
        super(VG_Window, self).__init__()

        # Load the .ui file:
        uic.loadUi("../ui/tp_vg.ui", self)

        # ===== VARIABLES ===== #
        self.TP = TPWindow
        self.TPMain = TPMainWindow

        self.TP.RST(self)

        # ===== WIDGETS ===== #
        # Button:
        self.BackButton = self.findChild(QPushButton, "tp_vg_BackButton")
        self.ActivateButton = self.findChild(QPushButton, "tp_vg_ACTIVATE")
        self.DeactivateButton = self.findChild(QPushButton, "tp_vg_DEACTIVATE")

        # INITIALISE:
        self.RESET()

        # ===== FUNCTIONS ===== #
        # Click Button:
        self.BackButton.clicked.connect(self.BACK)
        self.ActivateButton.clicked.connect(self.Execute_VGActivate)
        self.DeactivateButton.clicked.connect(self.Execute_VGDeactivate)

        # ===== PyQt WINDOW ===== #
        self.show()  

    def Execute_VGActivate(self):

        # INIT:
        self.TP.AppendLOG("Executing VG-Activate...")
        self.ActivateButton.setEnabled(False)
        self.DeactivateButton.setEnabled(False)

        # EXECUTE:
        self.TP.TPClient.VG_EXECUTE("ACTIVATE")

    def Execute_VGDeactivate(self):

        # INIT:
        self.TP.AppendLOG("Executing VG-Deactivate...")
        self.ActivateButton.setEnabled(False)
        self.DeactivateButton.setEnabled(False)

        # EXECUTE:
        self.TP.TPClient.VG_EXECUTE("DEACTIVATE")

    def RESET(self):
        self.ActivateButton.setEnabled(True)
        self.DeactivateButton.setEnabled(True)

    # ========================================= # 

    def BACK(self):
        self.close()

    # Execute if EDIT WINDOW is CLOSED:
    def closeEvent(self, *args, **kwargs):

        self.TP.TPServer.CANCELtp()

        self.TP.TPWindow.removeWidget(self)
        self.TPMain.show()

        self.TP.AppendLOG("VG window closed.")

# ===================================================================================================== #
# ===================================================================================================== #

# VG WINDOW:

class VGR_Window(QWidget):

    def __init__(self, TPWindow, TPMainWindow):

        # Initialise:
        super(VGR_Window, self).__init__()

        # Load the .ui file:
        uic.loadUi("../ui/tp_vgr.ui", self)

        # ===== VARIABLES ===== #
        self.TP = TPWindow
        self.TPMain = TPMainWindow

        self.TP.RST(self)

        # ===== WIDGETS ===== #
        # Button:
        self.BackButton = self.findChild(QPushButton, "tp_vgr_BackButton")
        self.ActivateButton = self.findChild(QPushButton, "tp_vgr_ACTIVATE")
        self.DeactivateButton = self.findChild(QPushButton, "tp_vgr_DEACTIVATE")

        # INITIALISE:
        self.RESET()

        # ===== FUNCTIONS ===== #
        # Click Button:
        self.BackButton.clicked.connect(self.BACK)
        self.ActivateButton.clicked.connect(self.Execute_VGActivate)
        self.DeactivateButton.clicked.connect(self.Execute_VGDeactivate)

        # ===== PyQt WINDOW ===== #
        self.show()  

    def Execute_VGActivate(self):

        # INIT:
        self.TP.AppendLOG("Executing VG(ABB)-Activate...")
        self.ActivateButton.setEnabled(False)
        self.DeactivateButton.setEnabled(False)

        # EXECUTE:
        self.TP.TPClient.VGR_ABB_EXECUTE("ACTIVATE")

    def Execute_VGDeactivate(self):

        # INIT:
        self.TP.AppendLOG("Executing VG(ABB)-Deactivate...")
        self.ActivateButton.setEnabled(False)
        self.DeactivateButton.setEnabled(False)

        # EXECUTE:
        self.TP.TPClient.VGR_ABB_EXECUTE("DEACTIVATE")

    def RESET(self):
        self.ActivateButton.setEnabled(True)
        self.DeactivateButton.setEnabled(True)

    # ========================================= # 

    def BACK(self):
        self.close()

    # Execute if EDIT WINDOW is CLOSED:
    def closeEvent(self, *args, **kwargs):

        self.TP.TPServer.CANCELtp()

        self.TP.TPWindow.removeWidget(self)
        self.TPMain.show()

        self.TP.AppendLOG("VG(ABB) window closed.")

# ===================================================================================================== #
# ===================================================================================================== #

# VG WINDOW:

class VGR_Window(QWidget):

    def __init__(self, TPWindow, TPMainWindow):

        # Initialise:
        super(VGR_Window, self).__init__()

        # Load the .ui file:
        uic.loadUi("../ui/tp_vgr.ui", self)

        # ===== VARIABLES ===== #
        self.TP = TPWindow
        self.TPMain = TPMainWindow

        self.TP.RST(self)

        # ===== WIDGETS ===== #
        # Button:
        self.BackButton = self.findChild(QPushButton, "tp_vgr_BackButton")
        self.ActivateButton = self.findChild(QPushButton, "tp_vgr_ACTIVATE")
        self.DeactivateButton = self.findChild(QPushButton, "tp_vgr_DEACTIVATE")

        # INITIALISE:
        self.RESET()

        # ===== FUNCTIONS ===== #
        # Click Button:
        self.BackButton.clicked.connect(self.BACK)
        self.ActivateButton.clicked.connect(self.Execute_VGActivate)
        self.DeactivateButton.clicked.connect(self.Execute_VGDeactivate)

        # ===== PyQt WINDOW ===== #
        self.show()  

    def Execute_VGActivate(self):

        # INIT:
        self.TP.AppendLOG("Executing VG(ABB)-Activate...")
        self.ActivateButton.setEnabled(False)
        self.DeactivateButton.setEnabled(False)

        # EXECUTE:
        self.TP.TPClient.VGR_ABB_EXECUTE("ACTIVATE")

    def Execute_VGDeactivate(self):

        # INIT:
        self.TP.AppendLOG("Executing VG(ABB)-Deactivate...")
        self.ActivateButton.setEnabled(False)
        self.DeactivateButton.setEnabled(False)

        # EXECUTE:
        self.TP.TPClient.VGR_ABB_EXECUTE("DEACTIVATE")

    def RESET(self):
        self.ActivateButton.setEnabled(True)
        self.DeactivateButton.setEnabled(True)

    # ========================================= # 

    def BACK(self):
        self.close()

    # Execute if EDIT WINDOW is CLOSED:
    def closeEvent(self, *args, **kwargs):

        self.TP.TPServer.CANCELtp()

        self.TP.TPWindow.removeWidget(self)
        self.TPMain.show()

        self.TP.AppendLOG("VG(ABB) window closed.")

# ===================================================================================================== #
# ===================================================================================================== #

# SCHUNK WINDOW:

class Schunk_Window(QWidget):

    def __init__(self, TPWindow, TPMainWindow):

        # Initialise:
        super(Schunk_Window, self).__init__()

        # Load the .ui file:
        uic.loadUi("../ui/tp_schunk.ui", self)

        # ===== VARIABLES ===== #
        self.TP = TPWindow
        self.TPMain = TPMainWindow

        self.TP.RST(self)

        # ===== WIDGETS ===== #
        # Button:
        self.BackButton = self.findChild(QPushButton, "tp_schunk_BackButton")
        self.CloseButton = self.findChild(QPushButton, "tp_schunk_CLOSE")
        self.OpenButton = self.findChild(QPushButton, "tp_schunk_OPEN")

        # INITIALISE:
        self.RESET()

        # ===== FUNCTIONS ===== #
        # Click Button:
        self.BackButton.clicked.connect(self.BACK)
        self.CloseButton.clicked.connect(self.Execute_Close)
        self.OpenButton.clicked.connect(self.Execute_Open)

        # ===== PyQt WINDOW ===== #
        self.show()  

    def Execute_Close(self):

        # INIT:
        self.TP.AppendLOG("Executing Schunk(ABB)-Close...")
        self.CloseButton.setEnabled(False)
        self.OpenButton.setEnabled(False)

        # EXECUTE:
        self.TP.TPClient.SCHUNK_ABB_EXECUTE("CLOSE")

    def Execute_Open(self):

        # INIT:
        self.TP.AppendLOG("Executing Schunk(ABB)-Open...")
        self.CloseButton.setEnabled(False)
        self.OpenButton.setEnabled(False)

        # EXECUTE:
        self.TP.TPClient.SCHUNK_ABB_EXECUTE("OPEN")

    def RESET(self):
        self.CloseButton.setEnabled(True)
        self.OpenButton.setEnabled(True)

    # ========================================= # 

    def BACK(self):
        self.close()

    # Execute if EDIT WINDOW is CLOSED:
    def closeEvent(self, *args, **kwargs):

        self.TP.TPServer.CANCELtp()

        self.TP.TPWindow.removeWidget(self)
        self.TPMain.show()

        self.TP.AppendLOG("Schunk(ABB) window closed.")

# ===================================================================================================== #
# ===================================================================================================== #

# ZIMMER WINDOW:

class Zimmer_Window(QWidget):

    def __init__(self, TPWindow, TPMainWindow):

        # Initialise:
        super(Zimmer_Window, self).__init__()

        # Load the .ui file:
        uic.loadUi("../ui/tp_zimmer.ui", self)

        # ===== VARIABLES ===== #
        self.TP = TPWindow
        self.TPMain = TPMainWindow

        self.TP.RST(self)

        # ===== WIDGETS ===== #
        # Button:
        self.BackButton = self.findChild(QPushButton, "tp_zimmer_BackButton")
        self.CloseButton = self.findChild(QPushButton, "tp_zimmer_CLOSE")
        self.OpenButton = self.findChild(QPushButton, "tp_zimmer_OPEN")

        # INITIALISE:
        self.RESET()

        # ===== FUNCTIONS ===== #
        # Click Button:
        self.BackButton.clicked.connect(self.BACK)
        self.CloseButton.clicked.connect(self.Execute_Close)
        self.OpenButton.clicked.connect(self.Execute_Open)

        # ===== PyQt WINDOW ===== #
        self.show()  

    def Execute_Close(self):

        # INIT:
        self.TP.AppendLOG("Executing Zimmer(ABB)-Close...")
        self.CloseButton.setEnabled(False)
        self.OpenButton.setEnabled(False)

        # EXECUTE:
        self.TP.TPClient.ZIMMER_ABB_EXECUTE("CLOSE")

    def Execute_Open(self):

        # INIT:
        self.TP.AppendLOG("Executing Zimmer(ABB)-Open...")
        self.CloseButton.setEnabled(False)
        self.OpenButton.setEnabled(False)

        # EXECUTE:
        self.TP.TPClient.ZIMMER_ABB_EXECUTE("OPEN")

    def RESET(self):
        self.CloseButton.setEnabled(True)
        self.OpenButton.setEnabled(True)

    # ========================================= # 

    def BACK(self):
        self.close()

    # Execute if EDIT WINDOW is CLOSED:
    def closeEvent(self, *args, **kwargs):

        self.TP.TPServer.CANCELtp()

        self.TP.TPWindow.removeWidget(self)
        self.TPMain.show()

        self.TP.AppendLOG("Zimmer(ABB) window closed.")

# ===================================================================================================== #
# ===================================================================================================== #

# ROBOTIQ WINDOW:

class Robotiq_Window(QWidget):

    def __init__(self, TPWindow, TPMainWindow):

        # Initialise:
        super(Robotiq_Window, self).__init__()

        # Load the .ui file:
        uic.loadUi("../ui/tp_robotiq.ui", self)

        # ===== VARIABLES ===== #
        self.TP = TPWindow
        self.TPMain = TPMainWindow

        self.TP.RST(self)

        # ===== WIDGETS ===== #
        # Button:
        self.BackButton = self.findChild(QPushButton, "tp_robotiq_BackButton")
        self.CloseButton = self.findChild(QPushButton, "tp_robotiq_CLOSE")
        self.OpenButton = self.findChild(QPushButton, "tp_robotiq_OPEN")

        # INITIALISE:
        self.RESET()

        # ===== FUNCTIONS ===== #
        # Click Button:
        self.BackButton.clicked.connect(self.BACK)
        self.CloseButton.clicked.connect(self.Execute_Close)
        self.OpenButton.clicked.connect(self.Execute_Open)

        # ===== PyQt WINDOW ===== #
        self.show()  

    def Execute_Close(self):

        # INIT:
        self.TP.AppendLOG("Executing Robotiq(UR)-Close...")
        self.CloseButton.setEnabled(False)
        self.OpenButton.setEnabled(False)

        # EXECUTE:
        self.TP.TPClient.ROBOTIQ_UR_EXECUTE("CLOSE")

    def Execute_Open(self):

        # INIT:
        self.TP.AppendLOG("Executing Robotiq(UR)-Open...")
        self.CloseButton.setEnabled(False)
        self.OpenButton.setEnabled(False)

        # EXECUTE:
        self.TP.TPClient.ROBOTIQ_UR_EXECUTE("OPEN")

    def RESET(self):
        self.CloseButton.setEnabled(True)
        self.OpenButton.setEnabled(True)

    # ========================================= # 

    def BACK(self):
        self.close()

    # Execute if EDIT WINDOW is CLOSED:
    def closeEvent(self, *args, **kwargs):

        self.TP.TPServer.CANCELtp()

        self.TP.TPWindow.removeWidget(self)
        self.TPMain.show()

        self.TP.AppendLOG("Robotiq(UR) window closed.")

# ===================================================================================================== #
# ===================================================================================================== #

def CheckFloat(INPUT):

    try:
        VALUE = float(INPUT)
        return(True, VALUE)
    
    except ValueError:
        return(False, 0.0)