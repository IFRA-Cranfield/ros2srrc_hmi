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

# main.py:
# MAIN WINDOW of our ros2srrc_hmi.

# ===== IMPORT REQUIRED COMPONENTS ===== #
# PyQt5:
from PyQt5 import uic
from PyQt5.QtWidgets import *
# Extra:
import sys

# HMI:
from launch import LaunchWindow

# =============================================================================== #
# CLASS -> MainWindow(QWidget):

class MainWindow(QMainWindow):

    def __init__(self):

        # Initialise:
        super(MainWindow, self).__init__()

        # Load the .ui file:
        uic.loadUi("../ui/main.ui", self)

        # ===== WIDGETS ===== #
        # HMI Window:
        self.HMIWindow = self.findChild(QGridLayout, "main_WINDOW")
        # LOG Output:
        self.LOG = self.findChild(QTextBrowser, "main_LogWindow")

        # SHOW -> ROS 2 Environment - LAUNCH window:
        self.HMIWindow.addWidget(LaunchWindow(self))

        # ===== PyQt WINDOW ===== #
        qr = self.frameGeometry()
        cp = QDesktopWidget().availableGeometry().center()
        qr.moveCenter(cp)
        self.move(qr.topLeft())

        self.setFixedSize(1800,950)

        self.show()     

# ===================================================================================== #
# ======================================= MAIN ======================================== #
# ===================================================================================== #

# Declare main window:
app = QApplication(sys.argv)
UIWindow = MainWindow()

# ===== PyQt -> EXECUTE THREAD/LOOP ===== #
app.exec_()