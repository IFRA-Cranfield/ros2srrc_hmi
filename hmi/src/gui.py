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

# gui.py:
# GUI Window -> Hosts Teach Pendant, Program Manager and Object Management Windows.

# ===== IMPORT REQUIRED COMPONENTS ===== #
# PyQt5:
from PyQt5 import uic
from PyQt5.QtWidgets import *
# Extra:
import sys,os

# HMI Windows:
from tp import TPMain_Window
from pm import PMMain_Window
from objectmgmt import OMWindow

# ===================================================================================================== #
# ===================================================================================================== #

# GUI WINDOW:

class GUI_Window(QWidget):

    def __init__(self, WINDOW, OPTION):

        # Initialise:
        super(GUI_Window, self).__init__()

        # Load the .ui file:
        PATH = os.path.join(os.path.expanduser('~'), 'dev_ws', 'src', 'ros2srrc_hmi', 'hmi')
        uic.loadUi(PATH + "/ui/gui.ui", self)

        # ===== VARIABLES ===== #
        self.WDW = WINDOW

        # ===== WIDGETS ===== #
        # Button:
        self.TPButton = self.findChild(QPushButton, "gui_TPButton")
        self.PMButton = self.findChild(QPushButton, "gui_PMButton")
        self.OMButton = self.findChild(QPushButton, "gui_OMButton")
        
        if OPTION == "Bringup":
            self.OMButton.hide()

        # ===== FUNCTIONS ===== #
        # Click Button:
        self.TPButton.clicked.connect(self.LaunchTP)
        self.PMButton.clicked.connect(self.LaunchPM)
        self.OMButton.clicked.connect(self.LaunchOM)
        self.TPButton.setEnabled(False)
        self.PMButton.setEnabled(False)
        self.OMButton.setEnabled(False)

        # ===== PyQt WINDOW ===== #
        self.show()  

    def LaunchTP(self):
        
        self.hide()
        self.WDW.GUI.addWidget(TPMain_Window(self.WDW, self))

    def LaunchPM(self):
        
        self.hide()
        self.WDW.GUI.addWidget(PMMain_Window(self.WDW, self))
    
    def LaunchOM(self):
        
        self.hide()
        self.WDW.GUI.addWidget(OMWindow(self.WDW, self))