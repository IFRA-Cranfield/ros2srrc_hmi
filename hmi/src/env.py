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

# env.py:
# ROS 2 Environment Window -> Gazebo, MoveIt!2, or Robot Bringup.

# ===== IMPORT REQUIRED COMPONENTS ===== #
# PyQt5:
from PyQt5 import QtCore, uic
from PyQt5.QtWidgets import *

# Extra:
import sys
import rclpy
import datetime
import threading
import time

# FUNCTIONS:
from functions.envlaunch import LAUNCH_Gazebo, LAUNCH_MoveIt2, LAUNCH_BringupABB, LAUNCH_BringupUR
from functions.envlaunch import CLOSE_Gazebo, CLOSE_MoveIt2, CLOSE_Bringup
from functions.hmiCAM import EmbedWDW
from functions.robstate import rsSUB

# HMI Windows:
from gui import GUI_Window

# =============================================================================== #
# CLASS -> ifraHMI(QWidget):

class ifraHMI(QWidget):

    LOG_SIGNAL = QtCore.pyqtSignal(str)
    RS_SIGNAL = QtCore.pyqtSignal(dict)

    def __init__(self, OPTION, HMIWindow, LaunchWindow):

        # Initialise:
        super(ifraHMI, self).__init__()

        # Load the .ui file:
        uic.loadUi("../ui/env.ui", self)

        # ===== VARIABLES ===== #
        self.HMI = HMIWindow
        self.LAUNCH = LaunchWindow
        
        self.PACKAGE = self.LAUNCH.PACKAGE
        self.CONFIG = self.LAUNCH.CONFIG
        
        self.CurrentEnvironment = OPTION

        self.IP = self.LAUNCH.IP
        self.ROB = self.LAUNCH.ROB
        self.EE = self.LAUNCH.EE

        # ===== WIDGETS ===== #
        # Button:
        self.BackButton = self.findChild(QPushButton, "env_BackButton")
        self.SwapButton = self.findChild(QPushButton, "env_SwapButton")

        # OutputText:
        self.PkgText = self.findChild(QLabel, "env_Pkg")
        self.PkgText.setText(self.PACKAGE)
        self.CnfText = self.findChild(QLabel, "env_Config")
        self.CnfText.setText(self.CONFIG)
        self.Title = self.findChild(QLabel, "env_Title")
        
        if self.CurrentEnvironment == "Gazebo":
            self.Title.setText("Gazebo Simulation Environment")
        elif self.CurrentEnvironment == "MoveIt!2":
            self.Title.setText("Gazebo Simulation Environment + MoveIt!2 Framework")
            self.ObjectList = []
        else:
            self.Title.setText("Robot Bringup Environment + MoveIt!2 Framework")

        self.JS_J1 = self.findChild(QLabel, "env_JSOutput_J1")
        self.JS_J2 = self.findChild(QLabel, "env_JSOutput_J2")
        self.JS_J3 = self.findChild(QLabel, "env_JSOutput_J3")
        self.JS_J4 = self.findChild(QLabel, "env_JSOutput_J4")
        self.JS_J5 = self.findChild(QLabel, "env_JSOutput_J5")
        self.JS_J6 = self.findChild(QLabel, "env_JSOutput_J6")
        self.JS_J7 = self.findChild(QLabel, "env_JSOutput_J7")

        self.EEP_x = self.findChild(QLabel, "env_EEPOutput_x")
        self.EEP_y = self.findChild(QLabel, "env_EEPOutput_y")
        self.EEP_z = self.findChild(QLabel, "env_EEPOutput_z")
        self.EEP_qx = self.findChild(QLabel, "env_EEPOutput_qx")
        self.EEP_qy = self.findChild(QLabel, "env_EEPOutput_qy")
        self.EEP_qz = self.findChild(QLabel, "env_EEPOutput_qz")
        self.EEP_qw = self.findChild(QLabel, "env_EEPOutput_qw")

        self.RSC_init()

        # ===== FUNCTIONS ===== #
        # Click Button:
        self.BackButton.clicked.connect(self.BACK)
        self.BackButton.setEnabled(False)

        self.SwapButton.clicked.connect(self.SWAP)
        self.SwapButton.setEnabled(False)
        
        if OPTION == "Gazebo":
            self.SwapButton.hide()
        elif OPTION == "Bringup":
            self.SwapButton.hide()

        # ===== FRAMES ===== #
        self.GUIFrame = self.findChild(QFrame, "env_GUI_Frame")
        self.JSFrame = self.findChild(QFrame, "env_JS_Frame")
        self.EEPFrame = self.findChild(QFrame, "env_EEP_Frame")

        # ===== HMI WINDOW ===== #
        self.EmbedWindow = self.findChild(QWidget, "env_EMBED")
        self.EmbedFrame = self.findChild(QFrame, "env_EMBED_Frame")
        self.EMBED = EmbedWDW(self)
        self.CurrentWindow = None

        # ===== GUI WINDOW ===== #
        self.GUI = self.findChild(QGridLayout, "env_GUI")
        self.GUIwdw = GUI_Window(self, self.CurrentEnvironment)
        self.GUI.addWidget(self.GUIwdw)

        # Signal:
        self.LOG_SIGNAL.connect(self.AppendLOG)
        self.RS_SIGNAL.connect(self.AppendRS)

        # LOG -> Window opened:
        self.AppendLOG("ifraHMI window for -> " + self.PACKAGE + "/" + self.CONFIG + ".")

        # LAUNCH:
        T1 = threading.Thread(target=self.LaunchEnv, daemon=True)
        T1.start()

        # ROS 2 Executor:
        self.EXECUTOR = None
        self.RSnode = None
    
        # ===== PyQt WINDOW ===== #
        self.show()  

    def relaunch(self, OPTION):
        
        # 1. Update -> PACKAGE and CONFIG:
        self.PACKAGE = self.LAUNCH.PACKAGE
        self.CONFIG = self.LAUNCH.CONFIG
        self.PkgText.setText(self.PACKAGE)
        self.CnfText.setText(self.CONFIG)
        
        self.CurrentEnvironment = OPTION

        self.BackButton.setEnabled(False)
        self.SwapButton.setEnabled(False)

        if self.CurrentEnvironment == "Gazebo":
            self.Title.setText("Gazebo Simulation Environment")

            # Buttons:
            self.SwapButton.hide()

        elif self.CurrentEnvironment == "MoveIt!2":
            self.Title.setText("Gazebo Simulation Environment + MoveIt!2 Framework")

            # Buttons:
            self.SwapButton.show()
            self.RSC_init()

            # GUI:
            self.GUIwdw = GUI_Window(self, self.CurrentEnvironment)
            self.GUI.addWidget(self.GUIwdw)

            # Object List:
            self.ObjectList = []

        else:
            self.Title.setText("Robot Bringup Environment + MoveIt!2 Framework")

            # Buttons:
            self.SwapButton.hide()
            self.RSC_init()

            # GUI:
            self.GUIwdw = GUI_Window(self, self.CurrentEnvironment)
            self.GUI.addWidget(self.GUIwdw)
            
        # 2 Launch Environment:
        T1 = threading.Thread(target=self.LaunchEnv, daemon=True)
        T1.start()

        # 3. Show:
        self.show() 

    def LaunchEnv(self):

        # LAUNCH -> Gazebo Simulation Environment:
        if self.CurrentEnvironment == "Gazebo":

            # Change size -> Embed Window:
            self.EmbedFrame.setGeometry(10, 110, 1361, 751)
            self.EmbedWindow.setGeometry(10, 10, 1341, 731)
            self.GUIFrame.hide()
            self.JSFrame.hide()
            self.EEPFrame.hide()
            
            RES = LAUNCH_Gazebo(self.PACKAGE, self.CONFIG)

            if RES:

                # Check if WDW is open:
                if self.EMBED.getWindowID("Gazebo"):
                    self.LOG_SIGNAL.emit("Gazebo Simulation Environment successfully launched.")
                else:
                    self.LOG_SIGNAL.emit("ERROR launching Gz Environment (WDW NOT FOUND).")
                    self.closeENVIRONMENT()
                    self.close()
                    return()
                
                # BUTTONS:
                self.BackButton.setEnabled(True)
            
            else:
                self.LOG_SIGNAL.emit("ERROR launching Gz Environment (TIMEOUT).")
                self.closeENVIRONMENT()
                self.close()
                return()
        
        # LAUNCH -> Gazebo Simulation Environment + MoveIt!2 Framework:
        elif self.CurrentEnvironment == "MoveIt!2":
            
            RES = LAUNCH_MoveIt2(self.PACKAGE,self.CONFIG)

            if RES:

                # Check if WDWs are open:
                if (self.EMBED.getWindowID("Gazebo") and self.EMBED.getWindowID("RViz")):
                    self.LOG_SIGNAL.emit("Gz+Mv!2 Environment successfully launched.")

                    # If everything is ok, launch the Robot State Monitoring:
                    self.RobState_Control()

                    # And enable the BUTTONS:
                    self.GUIwdw.TPButton.setEnabled(True)
                    self.GUIwdw.PMButton.setEnabled(True) 
                    self.GUIwdw.OMButton.setEnabled(True)

                else:
                    self.LOG_SIGNAL.emit("ERROR launching Gz+Mv!2 Environment (WDWs NOT FOUND).")
                    self.closeENVIRONMENT()
                    self.close()
                    return()

                # BUTTONS:
                self.BackButton.setEnabled(True)
                self.SwapButton.setEnabled(True)
                self.SwapButton.setText("Swap to: RViz")
            
            else:
                self.LOG_SIGNAL.emit("ERROR launching Gz+Mv!2 Environment (TIMEOUT).")
                self.closeENVIRONMENT()
                self.close()
                return()

        # LAUNCH -> Robot Bringup Environment + MoveIt!2 Framework:
        else:
            
            if "irb" in self.ROB:
                RES = LAUNCH_BringupABB(self.PACKAGE,self.CONFIG,self.IP)
            elif "ur" in self.ROB:
                RES = LAUNCH_BringupUR(self.PACKAGE,self.CONFIG,self.IP)
            else:
                self.LOG_SIGNAL.emit("ERROR launching Br+Mv!2 Environment (no launch file for ROB).")
                self.closeENVIRONMENT()
                self.close()
                return()
            
            if RES:

                # Check if WDW is open:
                if self.EMBED.getWindowID("RViz"):
                    self.LOG_SIGNAL.emit("Br+Mv!2 Environment successfully launched.")

                    # If everything is ok, launch the Robot State Monitoring:
                    self.RobState_Control()

                    # And enable the BUTTONS:
                    self.GUIwdw.TPButton.setEnabled(True)
                    self.GUIwdw.PMButton.setEnabled(True) 

                else:
                    self.LOG_SIGNAL.emit("ERROR launching Br+Mv!2 Environment (WDW NOT FOUND).")
                    self.closeENVIRONMENT()
                    self.close()
                    return()

                # BUTTONS:
                self.BackButton.setEnabled(True)
                self.SwapButton.setEnabled(True)
                self.SwapButton.setText("Swap to: RViz")

            else:
                self.LOG_SIGNAL.emit("ERROR launching Br+Mv!2 Environment (TIMEOUT).")
                self.closeENVIRONMENT()
                self.close()
                return()
            
        # EMBED -> Gz/RViz windows to HMI:
        self.embedWDW()
        return()
    
    def embedWDW(self):
    
        if self.CurrentEnvironment == "Gazebo":
            QtCore.QMetaObject.invokeMethod(self, "EMBED_GzWindow", QtCore.Qt.QueuedConnection)
        
        elif self.CurrentEnvironment == "MoveIt!2":
            QtCore.QMetaObject.invokeMethod(self, "EMBED_GzWindow", QtCore.Qt.QueuedConnection)
            QtCore.QMetaObject.invokeMethod(self, "HIDE_RVizWindow", QtCore.Qt.QueuedConnection)

        else:
            QtCore.QMetaObject.invokeMethod(self, "EMBED_RVizWindow", QtCore.Qt.QueuedConnection)

    # ============================== EMBED FUNCTIONS ============================== # 

    @QtCore.pyqtSlot()   
    def EMBED_GzWindow(self):
        self.EMBED.embed("Gazebo")   
        self.CurrentWindow = "Gazebo"     

    @QtCore.pyqtSlot()   
    def EMBED_RVizWindow(self):
        self.EMBED.embed("RViz")  
        self.CurrentWindow = "RViz"  

    @QtCore.pyqtSlot()   
    def HIDE_RVizWindow (self):
        self.EMBED.hideWDW("RViz")     

    @QtCore.pyqtSlot()
    def SWAP(self):
        
        self.SwapButton.setEnabled(False)

        if self.CurrentWindow == "Gazebo":
            
            self.EMBED.hideWDW("Gazebo")
            time.sleep(1)
            self.EMBED.embed("RViz")

            self.CurrentWindow = "RViz"

            self.SwapButton.setEnabled(True)
            self.SwapButton.setText("Swap to: Gazebo")

            self.LOG_SIGNAL.emit("VISUALIZATION WINDOW swapped to RViz.")

        else:

            self.EMBED.hideWDW("RViz")
            time.sleep(1)
            self.EMBED.embed("Gazebo")

            self.CurrentWindow = "Gazebo"

            self.SwapButton.setEnabled(True)
            self.SwapButton.setText("Swap to: RViz")

            self.LOG_SIGNAL.emit("VISUALIZATION WINDOW swapped to Gazebo.")
            
    def detachWDW(self):

        if self.CurrentEnvironment == "Gazebo":
            time.sleep(1)
            self.EMBED.detach("Gazebo")
            
        elif self.CurrentEnvironment == "MoveIt!2":
            time.sleep(1)
            self.EMBED.detach("Gazebo")
            time.sleep(1)
            self.EMBED.detach("RViz")
        
        else: 
            time.sleep(1)
            self.EMBED.detach("RViz")
        
        self.CurrentWindow = None

    def closeENVIRONMENT(self):

        if self.CurrentEnvironment == "Gazebo":
            CLOSE_Gazebo()
        elif self.CurrentEnvironment == "MoveIt!2":        
            CLOSE_MoveIt2()
        else:
            CLOSE_Bringup()

    # ============================== ROBOT STATE MONITORING ============================== # 
   
    def RobState_Control(self):
        
        self.EXECUTOR = rclpy.executors.MultiThreadedExecutor()
        
        self.RSnode = rsSUB(self.RS_SIGNAL)
        self.EXECUTOR.add_node(self.RSnode)

        T = threading.Thread(target=self.EXECUTOR.spin, daemon=True)
        T.start()

    def RSC_init(self):

        self.JS_J1.setText("N/A")
        self.JS_J2.setText("N/A")
        self.JS_J3.setText("N/A")
        self.JS_J4.setText("N/A")
        self.JS_J5.setText("N/A")
        self.JS_J6.setText("N/A")
        self.JS_J7.setText("N/A")

        self.EEP_x.setText("N/A")
        self.EEP_y.setText("N/A")
        self.EEP_z.setText("N/A")
        self.EEP_qx.setText("N/A")
        self.EEP_qy.setText("N/A")
        self.EEP_qz.setText("N/A")
        self.EEP_qw.setText("N/A")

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

    # ========================================= # 

    def AppendLOG(self, MSG):
    
        now = datetime.datetime.now()
        self.HMI.LOG.append("(" + now.strftime('%Y-%m-%d %H:%M:%S') + ") - " + self.CurrentEnvironment)
        self.HMI.LOG.append("Message: " + MSG)
        self.HMI.LOG.append("")

    def BACK(self):

        # Detach -> Current Window:
        self.detachWDW()
        time.sleep(1.0)

        self.closeENVIRONMENT()
        self.close()

    # Execute if EDIT WINDOW is CLOSED:
    def closeEvent(self, *args, **kwargs):

        # Size back to normal -> Embed Window:
        if self.CurrentEnvironment == "Gazebo":
        
            self.EmbedFrame.setGeometry(10, 110, 1361, 541)
            self.EmbedWindow.setGeometry(10, 10, 1341, 521)
            self.GUIFrame.show()
            self.JSFrame.show()
            self.EEPFrame.show()

        
        # Remove all widgets in self.GUI:
        for i in reversed(range(self.GUI.count())):  
            widget = self.GUI.itemAt(i).widget()
            if widget is not None:
                self.GUI.removeWidget(widget)
                widget.deleteLater()
                widget = None
        
        if self.RSnode is not None:
            self.EXECUTOR.remove_node(self.RSnode) 
            self.RSnode.destroy_node()
            self.EXECUTOR.shutdown()
        
        rclpy.shutdown()

        self.hide()
        self.LAUNCH.show()
        
        self.AppendLOG("Window closed.")