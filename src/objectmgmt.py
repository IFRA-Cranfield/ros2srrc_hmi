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

# objectmgmt.py
# HMI -> Object Manager.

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
from pm import PMMain_Window

# FUNCTIONS:
from functions.hmiCAM import ImgSUB
from functions.configcheck import CHECKObjects
from functions.objectGz import EntityClient

# =============================================================================== #
# CLASS -> OMWindow(QWidget):

class OMWindow(QWidget):

    LOG_SIGNAL = QtCore.pyqtSignal(str)

    def __init__(self, HMIWindow, MoveIt2Window):

        # Initialise:
        super(OMWindow, self).__init__()

        # Load the .ui file:
        PATH = os.path.join(os.path.expanduser('~'), 'dev_ws', 'src', 'ros2srrc_hmi')
        uic.loadUi(PATH + "/ui/objectmgmt.ui", self)

        # ===== VARIABLES ===== #
        self.HMI = HMIWindow
        self.MV = MoveIt2Window

        self.EXECUTOR = self.MV.EXECUTOR

        self.ObjectList = self.MV.ObjectList

        self.defaultPKG = MoveIt2Window.PACKAGE

        self.PACKAGE = None
        self.OBJECT = None

        # ===== WIDGETS ===== #
        # Button:
        self.BackButton = self.findChild(QPushButton, "objectmgmt_BackButton")
        
        self.ResetButton = self.findChild(QPushButton, "objectmgmt_ResetButton")
        
        self.PkgSelectButton = self.findChild(QPushButton, "objectmgmt_PackageButton")
        self.ObjSelectButton = self.findChild(QPushButton, "objectmgmt_ObjectButton")
        self.SpawnButton = self.findChild(QPushButton, "objectmgmt_SpawnButton")
        self.DeleteButton = self.findChild(QPushButton, "objectmgmt_DeleteButton")

        # Input:

        self.PkgText = self.findChild(QLineEdit, "objectmgmt_PackageInput")

        self.x = self.findChild(QLineEdit, "objectmgmt_x")
        self.y = self.findChild(QLineEdit, "objectmgmt_y")
        self.z = self.findChild(QLineEdit, "objectmgmt_z")
        self.qx = self.findChild(QLineEdit, "objectmgmt_qx")
        self.qy = self.findChild(QLineEdit, "objectmgmt_qy")
        self.qz = self.findChild(QLineEdit, "objectmgmt_qz")
        self.qw = self.findChild(QLineEdit, "objectmgmt_qw")

        # Form:
        self.ObjForm = self.findChild(QComboBox, "objectmgmt_ObjectForm")
        self.DelForm = self.findChild(QComboBox, "objectmgmt_DeleteForm")

        # CAMERA WINDOW:
        self.CAMWindow = self.findChild(QLabel, "objectmgmt_CAM")

        # ===== FUNCTIONS ===== #
        # Click Button:
        self.BackButton.clicked.connect(self.BACK)
        self.ResetButton.clicked.connect(self.RESET)
        self.PkgSelectButton.clicked.connect(self.PkgSelect)
        self.ObjSelectButton.clicked.connect(self.ObjSelect)
        self.SpawnButton.clicked.connect(self.SPAWN)
        self.DeleteButton.clicked.connect(self.DELETE)
        # Signal:
        self.LOG_SIGNAL.connect(self.AppendLOG)

        # LOG -> Window opened:
        self.AppendLOG("OMWindow ready.")
        
        # CAMERA NODE:
        self.CAMnode = ImgSUB(self.CAMWindow, self.CAMWindow.width(), self.CAMWindow.height())
        self.EXECUTOR.add_node(self.CAMnode)

        # ENTITY NODE:
        self.EntityNode = EntityClient(self)
        self.EXECUTOR.add_node(self.EntityNode)

        # INIT:
        self.RESET()

        # ===== PyQt WINDOW ===== #
        self.show()  

    def AppendLOG(self, MSG):
    
        now = datetime.datetime.now()
        self.HMI.LOG.append("(" + now.strftime('%Y-%m-%d %H:%M:%S') + ") - OM WINDOW")
        self.HMI.LOG.append("Message: " + MSG)
        self.HMI.LOG.append("")

    def RESET(self):
        
        # 1. BUTTONS:
        self.ResetButton.setEnabled(False)
        
        self.PkgSelectButton.setEnabled(True)
        self.ObjSelectButton.setEnabled(False)
        
        self.SpawnButton.setEnabled(False)
        self.DeleteButton.setEnabled(True)

        # 2. INPUTS:
        self.PkgText.setText(self.defaultPKG + "_gazebo")
        self.x.clear()
        self.y.clear()
        self.z.clear()
        self.qx.clear()
        self.qy.clear()
        self.qz.clear()
        self.qw.clear()

        # 3. FORMS:
        self.ObjForm.clear()
        self.InitDELETEform()

        # 4. VARIABLES:
        self.PACKAGE = None
        self.OBJECT = None

    def InitDELETEform(self):

        self.DelForm.clear()

        for x in self.ObjectList:
            self.DelForm.addItem(x)

    def PkgSelect(self):

        pkgRES = CHECKObjects(self.PkgText.text())

        if pkgRES["Success"]:
            
            self.PACKAGE = self.PkgText.text()
            self.AppendLOG(pkgRES["Message"])
            
            for x in pkgRES["ObjectList"]:
                OBJ = x.replace(".urdf", "")
                self.ObjForm.addItem(OBJ)

            self.PkgSelectButton.setEnabled(False)
            self.ObjSelectButton.setEnabled(True)
            self.ResetButton.setEnabled(True)
            self.DeleteButton.setEnabled(False)

        else:
            self.AppendLOG(pkgRES["Message"])

    def ObjSelect(self):

        self.OBJECT = self.ObjForm.currentText()
    
        self.ObjSelectButton.setEnabled(False)
        self.SpawnButton.setEnabled(True)

        self.x.setText("0.0")
        self.y.setText("0.0")
        self.z.setText("0.0")
        self.qx.setText("0.0")
        self.qy.setText("0.0")
        self.qz.setText("0.0")
        self.qw.setText("0.0")

    def SPAWN(self):

        self.SpawnButton.setEnabled(False)
        check = True
        
        if (self.isfloat(self.x.text())):
            X = float(self.x.text())
        else:
            check = False
        if (self.isfloat(self.y.text())):
            Y = float(self.y.text())
        else:
            check = False
        if (self.isfloat(self.z.text())):
            Z = float(self.z.text())
        else:
            check = False
        if (self.isfloat(self.qx.text())):
            QX = float(self.qx.text())
        else:
            check = False
        if (self.isfloat(self.qy.text())):
            QY = float(self.qy.text())
        else:
            check = False
        if (self.isfloat(self.qz.text())):
            QZ = float(self.qz.text())
        else:
            check = False
        if (self.isfloat(self.qw.text())):
            QW = float(self.qw.text())
        else:
            check = False

        if not check:
            self.AppendLOG("ERROR -> 6DoF Pose values must be float numbers. Please try again.")
            return()
        
        self.EntityNode.SPAWN(self.PACKAGE, self.OBJECT, X, Y, Z, QX, QY, QZ, QW)

    def DELETE(self):

        self.DeleteButton.setEnabled(False)

        objDEL = self.DelForm.currentText()
        self.EntityNode.DELETE(objDEL)

    def isfloat(self, num):
        try:
            float(num)
            return True
        except ValueError:
            return False

    # ========================================= # 

    def BACK(self):
        self.close()

    # Execute if EDIT WINDOW is CLOSED:
    def closeEvent(self, *args, **kwargs):

        self.MV.ObjectList = self.ObjectList

        self.EXECUTOR.remove_node(self.CAMnode)
        #self.CAMnode.destroy_node()

        self.EXECUTOR.remove_node(self.EntityNode)
        #self.CAMnode.destroy_node()

        self.HMI.HMIWindow.removeWidget(self)

        self.EXECUTOR.add_node(self.MV.CAMnode)
        self.MV.show()

        self.AppendLOG("Window closed.")