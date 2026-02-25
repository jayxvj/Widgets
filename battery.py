import sys
import psutil
from PyQt6.QtWidgets import QApplication, QMainWindow
from PyQt6.QtCore import QTimer, Qt
import pyqtgraph.opengl as gl
import numpy as np

class InteractiveBattery(QMainWindow):
    def __init__(self):
        super().__init__()

        # --- 1. THE "GHOST" WINDOW SETUP ---
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(400, 600)

        # --- 2. 3D ENGINE SETUP ---
        self.view = gl.GLViewWidget()
        self.view.setBackgroundColor(0, 0, 0, 0) # Transparent background
        self.setCentralWidget(self.view)
        
        # Grid/Environment
        grid = gl.GLGridItem()
        grid.scale(2, 2, 1)
        self.view.addItem(grid)

        # --- 3. THE BATTERY CORE (The "Liquid") ---
        self.battery_mesh = gl.GLMeshItem(
            meshdata=gl.MeshData.cylinder(rows=30, cols=30, radius=[2, 2], length=1),
            smooth=True, shader='shaded', color=(0.2, 1, 0.5, 0.6)
        )
        self.view.addItem(self.battery_mesh)

        # --- 4. DATA INTERACTION ---
        self.timer = QTimer()
        self.timer.timeout.connect(self.live_update)
        self.timer.start(1000)

        self.rotation_angle = 0

    def live_update(self):
        battery = psutil.sensors_battery()
        percent = battery.percent
        is_charging = battery.power_plugged

        # Smooth Rotation
        self.rotation_angle += 2
        self.battery_mesh.resetTransform()
        
        # Animate Height based on Charge
        # Scale: Z-axis represents the percentage
        z_scale = (percent / 100) * 5
        self.battery_mesh.scale(1, 1, z_scale)
        self.battery_mesh.rotate(self.rotation_angle, 0, 0, 1)

        # Dynamic Visual Logic
        if is_charging:
            # Pulsing "Charging" Color
            glow = (np.sin(self.rotation_angle * 0.1) + 1) / 2
            self.battery_mesh.setColor((0.2, 1, 0.2, 0.3 + (glow * 0.5)))
        else:
            if percent < 20:
                self.battery_mesh.setColor((1, 0.2, 0.2, 0.8)) # Danger Red
            else:
                self.battery_mesh.setColor((0.2, 0.6, 1, 0.7)) # Cyber Blue

    # Allow dragging the 3D widget around the screen
    def mousePressEvent(self, event):
        self.oldPos = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event):
        delta = event.globalPosition().toPoint() - self.oldPos
        self.move(self.x() + delta.x(), self.y() + delta.y())
        self.oldPos = event.globalPosition().toPoint()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = InteractiveBattery()
    window.show()
    sys.exit(app.exec())