import pygame
import math
import numpy as np
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *

WIN_DIM = (800, 600)
tex_item = None
tex_base = None
LAMP_POS = [0.0, 12.0, 0.0, 1.0]
LEVEL_Y = -1.0

def linear_int(a, b, f):
    return a + (b - a) * f

def get_projection_shadow(l_pos, plane):
    d = np.dot(l_pos, plane)
    mat = np.identity(4, dtype=np.float32)
    mat[0][0] = d - l_pos[0] * plane[0]
    mat[1][0] = 0.0 - l_pos[0] * plane[1]
    mat[2][0] = 0.0 - l_pos[0] * plane[2]
    mat[3][0] = 0.0 - l_pos[0] * plane[3]
    mat[0][1] = 0.0 - l_pos[1] * plane[0]
    mat[1][1] = d - l_pos[1] * plane[1]
    mat[2][1] = 0.0 - l_pos[1] * plane[2]
    mat[3][1] = 0.0 - l_pos[1] * plane[3]
    mat[0][2] = 0.0 - l_pos[2] * plane[0]
    mat[1][2] = 0.0 - l_pos[2] * plane[1]
    mat[2][2] = d - l_pos[2] * plane[2]
    mat[3][2] = 0.0 - l_pos[2] * plane[3]
    mat[0][3] = 0.0 - l_pos[3] * plane[0]
    mat[1][3] = 0.0 - l_pos[3] * plane[1]
    mat[2][3] = 0.0 - l_pos[3] * plane[2]
    mat[3][3] = d - l_pos[3] * plane[3]
    return mat

def load_img(path):
    try:
        surf = pygame.image.load(path)
        img_str = pygame.image.tostring(surf, 'RGBA', 1)
        w, h = surf.get_size()
        tid = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, tid)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, w, h, 0, GL_RGBA, GL_UNSIGNED_BYTE, img_str)
        return tid
    except:
        return None

def render_mesh():
    glBegin(GL_QUADS)
    glNormal3f(0,0,1); glTexCoord2f(0,0); glVertex3f(-1,-1, 1)
    glNormal3f(0,0,1); glTexCoord2f(1,0); glVertex3f( 1,-1, 1)
    glNormal3f(0,0,1); glTexCoord2f(1,1); glVertex3f( 1, 1, 1)
    glNormal3f(0,0,1); glTexCoord2f(0,1); glVertex3f(-1, 1, 1)
    glNormal3f(0,0,-1); glTexCoord2f(1,0); glVertex3f(-1,-1,-1)
    glNormal3f(0,0,-1); glTexCoord2f(1,1); glVertex3f(-1, 1,-1)
    glNormal3f(0,0,-1); glTexCoord2f(0,1); glVertex3f( 1, 1,-1)
    glNormal3f(0,0,-1); glTexCoord2f(0,0); glVertex3f( 1,-1,-1)
    glNormal3f(0,1,0); glTexCoord2f(0,1); glVertex3f(-1, 1,-1)
    glNormal3f(0,1,0); glTexCoord2f(0,0); glVertex3f(-1, 1, 1)
    glNormal3f(0,1,0); glTexCoord2f(1,0); glVertex3f( 1, 1, 1)
    glNormal3f(0,1,0); glTexCoord2f(1,1); glVertex3f( 1, 1,-1)
    glNormal3f(0,-1,0); glTexCoord2f(1,1); glVertex3f(-1,-1,-1)
    glNormal3f(0,-1,0); glTexCoord2f(0,1); glVertex3f( 1,-1,-1)
    glNormal3f(0,-1,0); glTexCoord2f(0,0); glVertex3f( 1,-1, 1)
    glNormal3f(0,-1,0); glTexCoord2f(1,0); glVertex3f(-1,-1, 1)
    glNormal3f(1,0,0); glTexCoord2f(1,0); glVertex3f( 1,-1,-1)
    glNormal3f(1,0,0); glTexCoord2f(1,1); glVertex3f( 1, 1,-1)
    glNormal3f(1,0,0); glTexCoord2f(0,1); glVertex3f( 1, 1, 1)
    glNormal3f(1,0,0); glTexCoord2f(0,0); glVertex3f( 1,-1, 1)
    glNormal3f(-1,0,0); glTexCoord2f(0,0); glVertex3f(-1,-1,-1)
    glNormal3f(-1,0,0); glTexCoord2f(1,0); glVertex3f(-1,-1, 1)
    glNormal3f(-1,0,0); glTexCoord2f(1,1); glVertex3f(-1, 1, 1)
    glNormal3f(-1,0,0); glTexCoord2f(0,1); glVertex3f(-1, 1,-1)
    glEnd()

def render_ceiling_light():
    glPushMatrix()
    glTranslatef(LAMP_POS[0], LAMP_POS[1], LAMP_POS[2])
    glMaterialfv(GL_FRONT, GL_EMISSION, [1.0, 1.0, 0.9, 1.0])
    glColor3f(1.0, 1.0, 0.9)
    glScalef(0.5, 0.5, 0.5)
    render_mesh()
    glMaterialfv(GL_FRONT, GL_EMISSION, [0.0, 0.0, 0.0, 1.0])
    glPopMatrix()

def animate_toast(factor, shade=False):
    accel = pow(factor, 2)
    rot_val = linear_int(0, 90, accel)

    if factor > 0.85:
        bounce = math.sin((factor - 0.85) * 20) * 10 * (1 - factor)
        rot_val += bounce

    if not shade:
        glEnable(GL_TEXTURE_2D)
        if tex_item: glBindTexture(GL_TEXTURE_2D, tex_item)
        glColor3f(1.0, 0.95, 0.8)
    else:
        glColor3f(0.0, 0.0, 0.0)

    glPushMatrix()
    glTranslatef(0.0, LEVEL_Y, 0.0)
    glRotatef(rot_val, 1, 0, 0)
    glTranslatef(0.0, 0.8, 0.0) 
    glScalef(0.8, 0.8, 0.1) 
    render_mesh()
    glPopMatrix()

    if not shade:
        glDisable(GL_TEXTURE_2D)

def render_surface():
    glEnable(GL_TEXTURE_2D)
    if tex_base: glBindTexture(GL_TEXTURE_2D, tex_base)
    glColor3f(0.7, 0.7, 0.75)
    glBegin(GL_QUADS)
    glNormal3f(0, 1, 0)
    
    phys_size = 40.0
    tex_repeat = 3.0

    glTexCoord2f(0, 0);           glVertex3f(-phys_size, LEVEL_Y, phys_size)
    glTexCoord2f(tex_repeat, 0);  glVertex3f( phys_size, LEVEL_Y, phys_size)
    glTexCoord2f(tex_repeat, tex_repeat); glVertex3f( phys_size, LEVEL_Y, -phys_size)
    glTexCoord2f(0, tex_repeat);  glVertex3f(-phys_size, LEVEL_Y, -phys_size)
    glEnd()
    glDisable(GL_TEXTURE_2D)

def setup_gl():
    pygame.init()
    pygame.display.set_mode(WIN_DIM, DOUBLEBUF | OPENGL)
    pygame.display.set_caption("Pan")
    gluPerspective(50, (WIN_DIM[0] / WIN_DIM[1]), 0.1, 100.0)
    gluLookAt(0,2, 7, 0, 0, 0, 0, 1, 0)
    
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    
    glLightfv(GL_LIGHT0, GL_POSITION, LAMP_POS)
    glLightfv(GL_LIGHT0, GL_AMBIENT, [0.2, 0.2, 0.2, 1.0])
    glLightfv(GL_LIGHT0, GL_DIFFUSE, [1.0, 1.0, 0.9, 1.0])
    glLightfv(GL_LIGHT0, GL_SPECULAR, [1.0, 1.0, 1.0, 1.0])
    
    glLightf(GL_LIGHT0, GL_CONSTANT_ATTENUATION, 0.5)
    glLightf(GL_LIGHT0, GL_LINEAR_ATTENUATION, 0.02)
    glLightf(GL_LIGHT0, GL_QUADRATIC_ATTENUATION, 0.005)

    glEnable(GL_COLOR_MATERIAL)
    glColorMaterial(GL_FRONT, GL_AMBIENT_AND_DIFFUSE)
    
    glClearColor(0.5, 0.5, 0.5, 1.0)

    global tex_item, tex_base
    tex_item = load_img('pan.jpg')
    tex_base = load_img('mesa.jpg')

def run_app():
    setup_gl()
    clk = pygame.time.Clock()
    active = True
    trigger = False
    state = 0
    
    plane = [0.0, 1.0, 0.0, -LEVEL_Y]
    s_mat = get_projection_shadow(LAMP_POS, plane)
    s_ticks = 0

    while active:
        for ev in pygame.event.get():
            if ev.type == QUIT: active = False
            if ev.type == KEYDOWN:
                if ev.key == K_ESCAPE: active = False
                if ev.key == K_SPACE and not trigger:
                    trigger = True
                    s_ticks = pygame.time.get_ticks()
                if ev.key == K_r:
                    trigger = False
                    state = 0

        delta = 0.0
        if trigger:
            now = pygame.time.get_ticks()
            delta = min(1.0, (now - s_ticks) / 1200.0)
            if delta >= 1.0: state = 2
            else: state = 1
        
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        
        render_ceiling_light()
        render_surface()

        glDisable(GL_LIGHTING)
        glDisable(GL_TEXTURE_2D)
        glDepthMask(GL_FALSE)
        glPushMatrix()
        glMultMatrixf(s_mat)
        animate_toast(delta, shade=True)
        glPopMatrix()
        glDepthMask(GL_TRUE)
        glEnable(GL_LIGHTING)

        animate_toast(delta, shade=False)
        
        pygame.display.flip()
        clk.tick(60)

    pygame.quit()

if __name__ == "__main__":
    run_app()