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

# pm.py:
# Program Management Window -> Window to manage and execute our ROS 2-based robot programs.

# ===== IMPORT REQUIRED COMPONENTS ===== #
# PyQt5:
from PyQt5 import QtCore, uic
from PyQt5.QtWidgets import *

import os
import time, datetime

# Functions:
from functions.configcheck import CHECKPrograms

# TP SERVER + CLIENT:
from functions.pmclient import PMClient, PMServer

# ===================================================================================================== #
# ===================================================================================================== #

# MAIN WINDOW:

class PMMain_Window(QWidget):

    LOG_SIGNAL = QtCore.pyqtSignal(str)

    def __init__(self, WINDOW, GUIMain):

        # Initialise:
        super(PMMain_Window, self).__init__()

        # Load the .ui file:
        PATH = os.path.join(os.path.expanduser('~'), 'dev_ws', 'src', 'ros2srrc_hmi', 'hmi')
        uic.loadUi(PATH + "/ui/pm_main.ui", self)

        # ===== VARIABLES ===== #
        self.WDW = WINDOW
        self.GUIMain = GUIMain
        self.defaultPKG = self.WDW.PACKAGE

        self.PACKAGE = None
        self.PROGRAM = None

        # ===== WIDGETS ===== #
        # Button:
        self.BackButton = self.findChild(QPushButton, "pm_main_BackButton")
        self.SelectButton = self.findChild(QPushButton, "pm_main_PackageButton")
        self.ResetButton = self.findChild(QPushButton, "pm_main_RESET")
        self.ExecuteButton = self.findChild(QPushButton, "pm_main_ExecuteButton")
        self.CancelButton = self.findChild(QPushButton, "pm_main_CancelButton")
        self.PGButton = self.findChild(QPushButton, "pm_main_PGButton")
        # Form:
        self.ProgramForm = self.findChild(QComboBox, "pm_main_ProgramForm")
        # Input:
        self.PKG = self.findChild(QLineEdit, "pm_main_Pkg")
        # Signal:
        self.LOG_SIGNAL.connect(self.AppendLOG)

        # ===== FUNCTIONS ===== #
        # Click Button:
        self.BackButton.clicked.connect(self.BACK)
        self.SelectButton.clicked.connect(self.SelectPkg)
        self.ResetButton.clicked.connect(lambda: self.RESET(LOG=True))
        self.ExecuteButton.clicked.connect(self.ExecuteProgram)
        self.CancelButton.clicked.connect(self.CancelProgram)

        # Init: TP Client + TP Server:
        self.PMServer = PMServer(self)
        self.WDW.EXECUTOR.add_node(self.PMServer)
        self.PMClient = PMClient()
        self.WDW.EXECUTOR.add_node(self.PMClient)

        # Initialise:
        self.RESET()

        # ===== PyQt WINDOW ===== #
        self.show()  

    def RESET(self, LOG=False):

        if "ros2srrc" in self.defaultPKG:
            self.PKG.setText("ros2srrc_execution")
        else: 
            self.PKG.setText(self.defaultPKG + "_execution")    
        
        self.ProgramForm.clear()

        self.SelectButton.setEnabled(True)
        self.ResetButton.setEnabled(False)
        self.ExecuteButton.setEnabled(False)
        
        self.CancelButton.hide()
        
        self.PGButton.setEnabled(True)

        self.PACKAGE = None
        self.PROGRAM = None

        if LOG:
            self.AppendLOG("Buttons Re-Set. Please try again.")

    def SelectPkg(self):

        RES = CHECKPrograms(self.PKG.text())

        if RES["Success"] == False:
            self.AppendLOG(RES["Message"])
        
        else: 

            self.PACKAGE = self.PKG.text()
            self.AppendLOG(self.PACKAGE + " ROS 2 Package found. Please select the program from the list.")

            self.SelectButton.setEnabled(False)
            self.ExecuteButton.setEnabled(True)
            
            self.ResetButton.setEnabled(True)
            self.PGButton.setEnabled(False)

            for x in RES["ProgramList"]:
                self.ProgramForm.addItem(x)

    def ExecuteProgram(self):

        self.CancelButton.show()
        self.ExecuteButton.setEnabled(False)
        self.ResetButton.setEnabled(False)

        # Get PROGRAM:
        self.PROGRAM = self.ProgramForm.currentText()

        # EXECUTE:
        self.PMClient.EXECUTE(self.PACKAGE, self.PROGRAM)

    def CancelProgram(self):

        self.AppendLOG("CANCEL button pressed!")
        self.PMServer.CANCELPr()

    def AppendLOG(self, MSG):
    
        now = datetime.datetime.now()
        self.WDW.HMI.LOG.append("(" + now.strftime('%Y-%m-%d %H:%M:%S') + ") - PM WINDOW")
        self.WDW.HMI.LOG.append("Message: " + MSG)
        self.WDW.HMI.LOG.append("")

    # ========================================= # 

    def BACK(self):
        self.close()

    # Execute if EDIT WINDOW is CLOSED:
    def closeEvent(self, *args, **kwargs):

        self.PMServer.CANCELPr()
        time.sleep(0.25)

        self.WDW.EXECUTOR.remove_node(self.PMServer)
        self.WDW.EXECUTOR.remove_node(self.PMClient)
        self.PMServer.destroy_node()
        self.PMClient.destroy_node()

        self.WDW.GUI.removeWidget(self)
        self.GUIMain.show()

        self.AppendLOG("Window closed.")