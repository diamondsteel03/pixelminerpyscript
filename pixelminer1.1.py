# pixelminer_v1_1_wavefront.py
# Requires: PyQt5, PyOpenGL, PyWavefront
# Place: grass.obj, stone.obj, log_oak.obj, Minecraftia.ttf in same folder

from PyQt5.QtWidgets import QApplication, QOpenGLWidget, QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout
from PyQt5.QtCore import QTimer, Qt, QPoint
from PyQt5.QtGui import QCursor, QFontDatabase, QFont
from OpenGL.GL import *
from OpenGL.GLU import *
import pywavefront
import sys
import math
import time
import os
import random

# -----------------------------
# Config
# -----------------------------
RENDER_RADIUS = 10
BLOCK_SIZE = 1.0
EYE_HEIGHT = 1.6
GRAVITY = -9.8
JUMP_SPEED = 5.0
MAX_RENDER_BLOCKS = 3500

MODEL_FILENAMES = ["grass.obj", "stone.obj", "log_oak.obj"]
FONT_FILENAME = "Minecraftia.ttf"

# -----------------------------
# Load models via PyWavefront
# -----------------------------
class ModelManager:
    def __init__(self, filenames):
        self.models = {}
        self.available = []
        for name in filenames:
            if os.path.exists(name):
                try:
                    mesh = pywavefront.Wavefront(name, collect_faces=True, parse=True)
                    self.models[name] = mesh
                    self.available.append(name)
                    print(f"[Models] Loaded {name}")
                except Exception as e:
                    print(f"[Models] Failed to load {name}: {e}")
                    self.models[name] = None
            else:
                print(f"[Models] {name} not found, fallback cube")
                self.models[name] = None

    def pick_random_model(self):
        if not self.available:
            return None
        return random.choice(self.available)

MODEL_MANAGER = ModelManager(MODEL_FILENAMES)

# -----------------------------
# Draw model at world position
# -----------------------------
def draw_model_at(model_name, ix, iy, iz):
    mesh = MODEL_MANAGER.models.get(model_name)
    if mesh is None:
        draw_fallback_cube_at(ix, iy, iz)
        return
    glPushMatrix()
    glTranslatef(ix * BLOCK_SIZE + 0.5 * BLOCK_SIZE, iy * BLOCK_SIZE, iz * BLOCK_SIZE + 0.5 * BLOCK_SIZE)
    for name, mesh_obj in mesh.meshes.items():
        glBegin(GL_TRIANGLES)
    for face in mesh_obj.faces:
        for vertex_i in face:
            vertex = mesh.vertices[vertex_i]
            color = mesh_obj.materials[0].diffuse if mesh_obj.materials else (1,1,1)
            glColor3f(*color)
            glVertex3f(vertex[0]*BLOCK_SIZE, vertex[1]*BLOCK_SIZE, vertex[2]*BLOCK_SIZE)
    glEnd()
    glPopMatrix()

def draw_fallback_cube_at(ix, iy, iz):
    x = ix * BLOCK_SIZE
    y = iy * BLOCK_SIZE
    z = iz * BLOCK_SIZE
    s = BLOCK_SIZE
    glBegin(GL_QUADS)
    # top
    glColor3f(0.5, 0.8, 0.5)
    glVertex3f(x, y+s, z+s)
    glVertex3f(x+s, y+s, z+s)
    glVertex3f(x+s, y+s, z)
    glVertex3f(x, y+s, z)
    # bottom
    glColor3f(0.3,0.5,0.3)
    glVertex3f(x, y, z)
    glVertex3f(x+s, y, z)
    glVertex3f(x+s, y, z+s)
    glVertex3f(x, y, z+s)
    # front
    glColor3f(0.35,0.7,0.35)
    glVertex3f(x, y, z+s)
    glVertex3f(x+s, y, z+s)
    glVertex3f(x+s, y+s, z+s)
    glVertex3f(x, y+s, z+s)
    # back
    glColor3f(0.28,0.6,0.28)
    glVertex3f(x+s, y, z)
    glVertex3f(x, y, z)
    glVertex3f(x, y+s, z)
    glVertex3f(x+s, y+s, z)
    # left
    glColor3f(0.3,0.65,0.3)
    glVertex3f(x, y, z)
    glVertex3f(x, y, z+s)
    glVertex3f(x, y+s, z+s)
    glVertex3f(x, y+s, z)
    # right
    glColor3f(0.3,0.65,0.3)
    glVertex3f(x+s, y, z+s)
    glVertex3f(x+s, y, z)
    glVertex3f(x+s, y+s, z)
    glVertex3f(x+s, y+s, z+s)
    glEnd()

# -----------------------------
# Terrain height function
# -----------------------------
def terrain_height_at(x, z):
    sx = x*0.12
    sz = z*0.11
    height = (3.0*math.sin(sx) + 2.5*math.cos(sz*0.9) + 1.8*math.sin(sx*0.5+sz*0.3))
    base = 6.0
    h = int(math.floor(base+height))
    return max(h,0)

# -----------------------------
# Main Window
# -----------------------------
class PixelMinerWindow(QOpenGLWidget):
    def __init__(self):
        super().__init__()
        self.setFocusPolicy(Qt.StrongFocus)
        self.cam_x = 0.0
        self.cam_y = 0.0
        self.cam_z = 0.0
        self.pitch = 0.0
        self.yaw = 0.0
        self.vy = 0.0
        self.keys = set()
        self.center_global = None
        self.setMouseTracking(True)
        self.last_time = time.time()
        self.in_title = True
        self.model_map = {}
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.updateScene)
        self.timer.start(16)
        print("[Game] PixelMiner 1.1 OBJ loaded")

    def set_title_overlay(self, widget):
        self.title_overlay = widget
        self.title_overlay.setParent(self)
        self.title_overlay.show()

    def start_game(self):
        if not self.in_title: return
        print("[Game] start pressed")
        self.in_title = False
        self.title_overlay.hide()
        hx = int(math.floor(self.cam_x))
        hz = int(math.floor(self.cam_z))
        self.cam_y = terrain_height_at(hx,hz) + EYE_HEIGHT
        self.vy = 0.0
        self.grabMouse()
        self.setCursor(Qt.BlankCursor)
        self.updateCenter()
        self.last_time = time.time()

    def showEvent(self, event):
        super().showEvent(event)
        if not self.in_title:
            self.grabMouse()
            self.setCursor(Qt.BlankCursor)
            self.updateCenter()

    def updateCenter(self):
        center = QPoint(self.width()//2,self.height()//2)
        self.center_global = self.mapToGlobal(center)
        QCursor.setPos(self.center_global)

    def initializeGL(self):
        glClearColor(0.529, 0.808, 0.922,1.0)
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_CULL_FACE)
        glCullFace(GL_BACK)
        glShadeModel(GL_SMOOTH)

    def resizeGL(self,w,h):
        if h==0:h=1
        glViewport(0,0,w,h)
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluPerspective(70.0,float(w)/float(h),0.1,200.0)
        glMatrixMode(GL_MODELVIEW)
        self.updateCenter()

    def paintGL(self):
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glLoadIdentity()
        if self.in_title: return
        glRotatef(-self.pitch,1.0,0.0,0.0)
        glRotatef(-self.yaw,0.0,1.0,0.0)
        glTranslatef(-self.cam_x*BLOCK_SIZE,-self.cam_y*BLOCK_SIZE,-self.cam_z*BLOCK_SIZE)
        self.draw_terrain()

    def updateScene(self):
        now = time.time()
        dt = now - self.last_time
        dt = min(dt,0.12)
        self.last_time = now
        if not self.in_title:
            v = 5.0*dt
            yaw_rad = math.radians(self.yaw)
            fx = -math.sin(yaw_rad)*v
            fz = math.cos(yaw_rad)*v
            rx = math.cos(yaw_rad)*v
            rz = math.sin(yaw_rad)*v
            if Qt.Key_W in self.keys: self.cam_x+=fx; self.cam_z+=fz
            if Qt.Key_S in self.keys: self.cam_x-=fx; self.cam_z-=fz
            if Qt.Key_A in self.keys: self.cam_x-=rx; self.cam_z-=rz
            if Qt.Key_D in self.keys: self.cam_x+=rx; self.cam_z+=rz
            self.vy += GRAVITY*dt
            self.cam_y += self.vy*dt
            hx=int(math.floor(self.cam_x))
            hz=int(math.floor(self.cam_z))
            ground=terrain_height_at(hx,hz)
            if self.cam_y<ground:self.cam_y=ground; self.vy=0.0
        self.update()

    def mouseMoveEvent(self,event):
        if self.center_global is None or self.in_title: return
        gp=event.globalPos()
        sens = 0.01
        dx=gp.x()-self.center_global.x()
        dy=gp.y()-self.center_global.y()
        self.yaw+=dx*0.12
        self.pitch-=dy*0.12
        self.pitch=max(min(self.pitch,89.0),-89.0)
        QCursor.setPos(self.center_global)

    def keyPressEvent(self,event):
        key=event.key()
        if key==Qt.Key_Escape:
            try:self.releaseMouse()
            except:pass
            QApplication.quit()
            return
        if self.in_title and key in [Qt.Key_Return,Qt.Key_Enter,Qt.Key_Space]:
            self.start_game()
            return
        if key==Qt.Key_Space and not self.in_title:
            hx=int(math.floor(self.cam_x))
            hz=int(math.floor(self.cam_z))
            ground=terrain_height_at(hx,hz)
            if abs(self.cam_y-ground)<0.01 or self.cam_y<=ground+0.01:
                self.vy=JUMP_SPEED
        self.keys.add(key)

    def keyReleaseEvent(self,event):
        key=event.key()
        self.keys.discard(key)

    def draw_terrain(self):
        px=int(math.floor(self.cam_x))
        pz=int(math.floor(self.cam_z))
        rendered=0
        for dz in range(-RENDER_RADIUS,RENDER_RADIUS+1):
            for dx in range(-RENDER_RADIUS,RENDER_RADIUS+1):
                wx=px+dx
                wz=pz+dz
                h=terrain_height_at(wx,wz)
                key=(wx,wz)
                if key not in self.model_map:
                    if MODEL_MANAGER.available:
                        rnd=(wx*928371+wz*689287)&0xffffffff
                        idx=rnd%len(MODEL_MANAGER.available)
                        self.model_map[key]=MODEL_MANAGER.available[idx]
                    else:self.model_map[key]=None
                model_name=self.model_map[key]
                for by in range(h):
                    rendered+=1
                    if rendered>MAX_RENDER_BLOCKS: break
                    draw_model_at(model_name,wx,by,wz)
                if rendered>MAX_RENDER_BLOCKS: break
            if rendered>MAX_RENDER_BLOCKS: break

# -----------------------------
# Title Overlay
# -----------------------------
class TitleOverlay(QWidget):
    def __init__(self,parent_gl):
        super().__init__(parent_gl)
        self.parent_gl=parent_gl
        self.setAttribute(Qt.WA_TransparentForMouseEvents,False)
        self.setStyleSheet("background-color: rgba(0,0,0,180); color: white;")
        self.init_ui()

    def init_ui(self):
        self.setGeometry(0,0,self.parent_gl.width(),self.parent_gl.height())
        layout=QVBoxLayout()
        layout.setContentsMargins(80,60,80,60)
        layout.setSpacing(18)
        if os.path.exists(FONT_FILENAME):
            try:
                fid=QFontDatabase.addApplicationFont(FONT_FILENAME)
                family=QFontDatabase.applicationFontFamilies(fid)[0] if fid!=-1 else None
                qf=QFont(family,36,QFont.Bold) if family else QFont("SansSerif",36,QFont.Bold)
            except: qf=QFont("SansSerif",36,QFont.Bold)
        else:qf=QFont("SansSerif",36,QFont.Bold)
        title=QLabel("PixelMiner 1.1")
        title.setFont(qf)
        title.setStyleSheet("color:#80FFAA;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        subtitle=QLabel("Jump, blue sky, random OBJ terrain")
        subtitle.setStyleSheet("font-size:13px;color:#DDDDDD;")
        subtitle.setAlignment(Qt.AlignCenter)
        layout.addWidget(subtitle)
        layout.addStretch(1)
        btn_layout=QHBoxLayout()
        btn_layout.addStretch(1)
        start_btn=QPushButton("Start Game")
        start_btn.setFixedSize(180,44)
        start_btn.setStyleSheet("background-color:#80FFAA;color:black;font-weight:bold;border-radius:6px;")
        start_btn.clicked.connect(self.on_start)
        btn_layout.addWidget(start_btn)
        btn_layout.addStretch(1)
        layout.addLayout(btn_layout)
        layout.addStretch(2)
        info=QLabel("Controls: W/A/S/D move, Space jump, Mouse look, Esc quit")
        info.setAlignment(Qt.AlignCenter)
        info.setStyleSheet("font-size:11px;color:#AAAAAA;")
        layout.addWidget(info)
        self.setLayout(layout)

    def on_start(self):
        self.parent_gl.start_game()

# -----------------------------
# Run App
# -----------------------------
app=QApplication(sys.argv)
window=PixelMinerWindow()
window.resize(1280,720)
title=TitleOverlay(window)
window.set_title_overlay(title)
window.show()
sys.exit(app.exec_())
