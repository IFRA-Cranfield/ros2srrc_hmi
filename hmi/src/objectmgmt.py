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

# objectmgmt.py:
# Object Management Window -> To spawn/delete objects to/from Gz Sim environment.

# ===== IMPORT REQUIRED COMPONENTS ===== #
# PyQt5:
from PyQt5 import QtCore, uic
from PyQt5.QtWidgets import *
# Extra:
import sys, os
import datetime

# FUNCTIONS:
from functions.configcheck import CHECKObjects
from functions.objectGz import EntityClient

# =============================================================================== #
# CLASS -> OMWindow(QWidget):

class OMWindow(QWidget):

    LOG_SIGNAL = QtCore.pyqtSignal(str)

    def __init__(self, WINDOW, GUIMain):

        # Initialise:
        super(OMWindow, self).__init__()

        # Load the .ui file:
        PATH = os.path.join(os.path.expanduser('~'), 'dev_ws', 'src', 'ros2srrc_hmi', 'hmi')
        uic.loadUi(PATH + "/ui/objectmgmt.ui", self)

        # ===== VARIABLES ===== #
        self.WDW = WINDOW
        self.GUIMain = GUIMain

        self.EXECUTOR = self.WDW.EXECUTOR
        self.ObjectList = self.WDW.ObjectList

        self.defaultPKG = self.WDW.PACKAGE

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

        self.xVAL = 0.0
        self.yVAL = 0.0
        self.zVAL = 0.0
        self.qxVAL = 0.0
        self.qyVAL = 0.0
        self.qzVAL = 0.0
        self.qwVAL = 0.0

        # Form:
        self.ObjForm = self.findChild(QComboBox, "objectmgmt_ObjectForm")
        self.DelForm = self.findChild(QComboBox, "objectmgmt_DeleteForm")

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

        # ENTITY NODE:
        self.EntityNode = EntityClient(self)
        self.EXECUTOR.add_node(self.EntityNode)

        # INIT:
        self.RESET()

        # ===== PyQt WINDOW ===== #
        self.show()  

    def RESET(self):
        
        # 1. BUTTONS:
        self.ResetButton.setEnabled(False)
        
        self.PkgSelectButton.setEnabled(True)
        self.ObjSelectButton.setEnabled(False)
        
        self.SpawnButton.setEnabled(False)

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

        # Check if -> DelForm is empty:
        if self.DelForm.count() == 0:
            self.DeleteButton.setEnabled(False)
        else:
            self.DeleteButton.setEnabled(True)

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

        self.x.setText(str(self.xVAL))
        self.y.setText(str(self.yVAL))
        self.z.setText(str(self.zVAL))
        self.qx.setText(str(self.qxVAL))
        self.qy.setText(str(self.qyVAL))
        self.qz.setText(str(self.qzVAL))
        self.qw.setText(str(self.qwVAL))

    def SPAWN(self):

        self.SpawnButton.setEnabled(False)
        check = True
        
        if (self.isfloat(self.x.text())):
            self.xVAL = float(self.x.text())
        else:
            check = False
        if (self.isfloat(self.y.text())):
            self.yVAL = float(self.y.text())
        else:
            check = False
        if (self.isfloat(self.z.text())):
            self.zVAL = float(self.z.text())
        else:
            check = False
        if (self.isfloat(self.qx.text())):
            self.qxVAL = float(self.qx.text())
        else:
            check = False
        if (self.isfloat(self.qy.text())):
            self.qyVAL = float(self.qy.text())
        else:
            check = False
        if (self.isfloat(self.qz.text())):
            self.qzVAL = float(self.qz.text())
        else:
            check = False
        if (self.isfloat(self.qw.text())):
            self.qwVAL = float(self.qw.text())
        else:
            check = False

        if not check:
            self.AppendLOG("ERROR -> 6DoF Pose values must be float numbers. Please try again.")
            return()
        
        self.EntityNode.SPAWN(self.PACKAGE, self.OBJECT, self.xVAL, self.yVAL, self.zVAL, self.qxVAL, self.qyVAL, self.qzVAL, self.qwVAL)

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
        
    def AppendLOG(self, MSG):
    
        now = datetime.datetime.now()
        self.WDW.HMI.LOG.append("(" + now.strftime('%Y-%m-%d %H:%M:%S') + ") - OM WINDOW")
        self.WDW.HMI.LOG.append("Message: " + MSG)
        self.WDW.HMI.LOG.append("")

    # ========================================= # 

    def BACK(self):
        self.close()

    # Execute if EDIT WINDOW is CLOSED:
    def closeEvent(self, *args, **kwargs):

        self.WDW.ObjectList = self.ObjectList

        self.EXECUTOR.remove_node(self.EntityNode)
        self.EntityNode.destroy_node()

        self.WDW.GUI.removeWidget(self)
        self.GUIMain.show()

        self.AppendLOG("Window closed.")