#!/usr/bin/python3
import sys
sys.dont_write_bytecode = True

# This solution works only if RVIZ is OPEN (not minimised), therefore we will discard it.

import subprocess
import cv2
import numpy as np
    
# ======================================================================== #
# ======================================================================== #

def getRVIZcapture(KEYWORD):
    
    # 1. Get the window ID of the RViz window:
    try:
        
        # wmctrl:
        windows_info = subprocess.check_output(['wmctrl', '-l'], stderr=subprocess.DEVNULL).decode('utf-8')
        
        # Look for windows that contain the keyword:
        for line in windows_info.splitlines():
            
            if KEYWORD in line:
                
                # Extract the window ID (found in the first column):
                WINDOW_ID = line.split()[0]
                break
                
    except subprocess.CalledProcessError:
        
        print(f"[RVIZ CAPTURE]: ERROR -> Could not find window with keyword '{KEYWORD}'.")
        return None
        
    # 2. Use xwd to capture the content of the RViz window (even if minimized):
    try:
        
        capture_cmd = ['xwd', '-id', WINDOW_ID]
        xwd_output = subprocess.check_output(capture_cmd, stderr=subprocess.DEVNULL)
        
        # Convert the xwd image to PNG using subprocess and pipe it directly into memory:
        convert_cmd = ['convert', 'xwd:-', 'png:-']
        convert_proc = subprocess.Popen(convert_cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        
        # Send the xwd data to the convert process:
        out, err = convert_proc.communicate(input=xwd_output)
        
        # Convert the output into an OpenCV image:
        img = cv2.imdecode(np.frombuffer(out, np.uint8), cv2.IMREAD_COLOR)
        
        if img is None:
            print(f"[RVIZ CAPTURE]: ERROR -> Failed to decode captured window image.")
            return None
        
        else:
            
            dark_grey_bgr = np.array([48, 48, 48], dtype=np.uint8)
            mask = cv2.inRange(img, dark_grey_bgr, dark_grey_bgr)
            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

            if contours:
                
                min_x = float('inf')
                min_y = float('inf')
                max_x = float('-inf')
                max_y = float('-inf')
                
                for contour in contours:
                    x, y, w, h = cv2.boundingRect(contour)
                    min_x = min(min_x, x)
                    min_y = min(min_y, y)
                    max_x = max(max_x, x + w)
                    max_y = max(max_y, y + h)

                IMAGE = img[min_y:max_y, min_x:max_x]
            
                return IMAGE

            else:
                
                return None
    
    except subprocess.CalledProcessError:
        print(f"[RVIZ CAPTURE]: ERROR -> Failed to capture window content for window ID {WINDOW_ID}.")
        return None

# ======================================================================== #
# ======================================================================== #

def main():
    
    window_keyword = "RViz"

    while True:
        
        IMG = getRVIZcapture(window_keyword)
        
        if IMG is not None:
            
            cv2.imshow("RViz Capture", IMG)
            cv2.waitKey(1)
            key = cv2.waitKey(1)
            if key == ord('e'):
                cv2.destroyWindow("RViz Capture")
                break

if __name__ == "__main__":
    main()