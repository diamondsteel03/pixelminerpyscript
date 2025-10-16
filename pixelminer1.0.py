from PyQt5.QtWidgets import QApplication, QOpenGLWidget
from PyQt5.QtCore import QTimer, Qt, QPoint
from PyQt5.QtGui import QCursor
from OpenGL.GL import *
from OpenGL.GLU import *
import sys
import math
import time

class GameWindow(QOpenGLWidget):
    def __init__(self):
        super().__init__()
        self.setFocusPolicy(Qt.StrongFocus)

        self.cam_x = 0.0
        self.cam_y = 1.6
        self.cam_z = 0.0
        self.pitch = 0.0
        self.yaw = 0.0

        self.keys = set()
        self.center_global = None
        self.setMouseTracking(True)

        self.last_time = time.time()

        self.show_title = True
        self.title_timer = 0

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.updateScene)
        self.timer.start(16)

    def showEvent(self, event):
        super().showEvent(event)
        print("Window shown, grabbing mouse and hiding cursor")
        self.grabMouse()
        self.setCursor(Qt.BlankCursor)
        self.updateCenter()

    def closeEvent(self, event):
        print("Window closed, releasing mouse")
        self.releaseMouse()
        super().closeEvent(event)

    def updateCenter(self):
        center = QPoint(self.width() // 2, self.height() // 2)
        self.center_global = self.mapToGlobal(center)
        QCursor.setPos(self.center_global)
        print(f"Mouse center updated to: {self.center_global}")

    def initializeGL(self):
        print("Initializing OpenGL")
        glClearColor(0.2, 0.3, 0.4, 1.0)
        glEnable(GL_DEPTH_TEST)

    def resizeGL(self, w, h):
        if h == 0:
            h = 1
        glViewport(0, 0, w, h)
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluPerspective(75.0, float(w) / float(h), 0.1, 100.0)
        glMatrixMode(GL_MODELVIEW)
        self.updateCenter()
        print(f"Resized window to: {w}x{h}")

    def paintGL(self):
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glLoadIdentity()


        glRotatef(-self.pitch, 1.0, 0.0, 0.0)
        glRotatef(-self.yaw, 0.0, 1.0, 0.0)
        glTranslatef(-self.cam_x, -self.cam_y, -self.cam_z)

        self.drawCube()

    def updateScene(self):
        now = time.time()
        dt = now - self.last_time
        self.last_time = now

        speed = 5.0 * dt
        yaw_rad = math.radians(self.yaw)

        forward_dx = -math.sin(yaw_rad) * speed
        forward_dz = math.cos(yaw_rad) * speed
        right_dx = math.cos(yaw_rad) * speed
        right_dz = math.sin(yaw_rad) * speed

        if Qt.Key_W in self.keys:
            self.cam_x += forward_dx
            self.cam_z += forward_dz
        if Qt.Key_S in self.keys:
            self.cam_x -= forward_dx
            self.cam_z -= forward_dz
        if Qt.Key_A in self.keys:
            self.cam_x -= right_dx
            self.cam_z -= right_dz
        if Qt.Key_D in self.keys:
            self.cam_x += right_dx
            self.cam_z += right_dz

        print(f"Camera position: x={self.cam_x:.2f}, y={self.cam_y:.2f}, z={self.cam_z:.2f}")
        print(f"Camera rotation: pitch={self.pitch:.2f}, yaw={self.yaw:.2f}")
        self.update()

    def mouseMoveEvent(self, event):
        if self.center_global is None:
            return
        gp = event.globalPos()
        dx = gp.x() - self.center_global.x()
        dy = gp.y() - self.center_global.y()

        sensitivity = 0.15
        self.yaw += dx * sensitivity
        self.pitch -= dy * sensitivity

        if self.pitch > 89.0:
            self.pitch = 89.0
        if self.pitch < -89.0:
            self.pitch = -89.0

        QCursor.setPos(self.center_global)
        print(f"Mouse moved: dx={dx}, dy={dy}, yaw={self.yaw:.2f}, pitch={self.pitch:.2f}")

    def keyPressEvent(self, event):
        key = event.key()
        if key == Qt.Key_Escape:
            print("Escape pressed, quitting")
            self.releaseMouse()
            QApplication.quit()
        self.keys.add(key)
        print(f"Key pressed: {key}, current keys: {self.keys}")

    def keyReleaseEvent(self, event):
        key = event.key()
        self.keys.discard(key)
        print(f"Key released: {key}, current keys: {self.keys}")

    def drawCube(self):
        glBegin(GL_QUADS)
        glColor3f(1.0, 0.0, 0.0)
        glVertex3f(1.0, 1.0, -1.0)
        glVertex3f(-1.0, 1.0, -1.0)
        glVertex3f(-1.0, 1.0, 1.0)
        glVertex3f(1.0, 1.0, 1.0)

        glColor3f(0.0, 1.0, 0.0)
        glVertex3f(1.0, -1.0, 1.0)
        glVertex3f(-1.0, -1.0, 1.0)
        glVertex3f(-1.0, -1.0, -1.0)
        glVertex3f(1.0, -1.0, -1.0)

        glColor3f(0.0, 0.0, 1.0)
        glVertex3f(1.0, 1.0, 1.0)
        glVertex3f(-1.0, 1.0, 1.0)
        glVertex3f(-1.0, -1.0, 1.0)
        glVertex3f(1.0, -1.0, 1.0)

        glColor3f(1.0, 1.0, 0.0)
        glVertex3f(1.0, -1.0, -1.0)
        glVertex3f(-1.0, -1.0, -1.0)
        glVertex3f(-1.0, 1.0, -1.0)
        glVertex3f(1.0, 1.0, -1.0)

        glColor3f(0.0, 1.0, 1.0)
        glVertex3f(-1.0, 1.0, 1.0)
        glVertex3f(-1.0, 1.0, -1.0)
        glVertex3f(-1.0, -1.0, -1.0)
        glVertex3f(-1.0, -1.0, 1.0)

        glColor3f(1.0, 0.0, 1.0)
        glVertex3f(1.0, 1.0, -1.0)
        glVertex3f(1.0, 1.0, 1.0)
        glVertex3f(1.0, -1.0, 1.0)
        glVertex3f(1.0, -1.0, -1.0)
        glEnd()
        print("Cube drawn")

app = QApplication(sys.argv)
window = GameWindow()
window.resize(1920, 1080)
window.showFullScreen()
print("Application started")
sys.exit(app.exec_())
print("Application exited")
