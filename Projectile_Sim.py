"""
File: Projectile_Sim.py
Author: Saran Kumar
Date: 2025-11-17
License: MIT
Description: Simulates Motion of a Projectile with toggleable options to make the motion more realistic
"""
__author__ = "Saran Kumar"
__license__ = "MIT"
__version__ = "1.0.0"
__watermark__ = "UMPOW_PROJECT_2025_PROJSIM"

import numpy as np
import matplotlib.pyplot as plt
import matplotlib 
matplotlib.use('TkAgg')
import matplotlib
matplotlib.rcParams['toolbar'] = 'None'
from matplotlib.widgets import Slider, Button, RadioButtons, TextBox
import matplotlib.animation as animation
import matplotlib.patches as patches
import matplotlib.colors as mc
from astropy import constants as c
from ambiance import Atmosphere as at

class Motion:
    def setup (self):

        self.axcolor = 'yellow'
        self.fig = None
        self.ax = None
        self.slider_axes = []
        self.slider = []
        self.line = None
        self.animation = None
        self.g_type = "Constant"
        self.ar_type = "None"
        
        self.alt = np.linspace(-5000,81000,1000)
        self.density_table = np.array([at(h).density[0] for h in self.alt])

        self.theta = 45
        self.v0 = 100
        self.w_speed = 0
        self.w_angle = 0
        self.rho = at(0).density
        self.r = 0.05
        self.A = self.r**2*np.pi
        self.m = 0.1
        self.dt = 0.001
        self.t_max = 100

        self.initiate()

    def initiate(self):
        self.fig = plt.figure(figsize=(16, 9), facecolor='antiquewhite')
        plt.subplots_adjust(left=0.05, right= 0.95, bottom=0.32, top=0.92, hspace=0.4)
        self.fig.patch.set_linewidth(7)
        self.fig.patch.set_edgecolor('darkgoldenrod')
        
        self.ax= plt.subplot2grid((1,1),(0,0))

        self.ax.clear()
        self.ax.grid(True)
        self.ax.set_xlabel("Horizontal distance (m)")
        self.ax.set_ylabel("Vertical distance (m)")
        self.ax.set_title("Realistic Projectile Motion", size='20', fontweight='bold', color = 'salmon')

        self.slider_axes = [
            plt.axes([0.65, 0.20, 0.25, 0.03], facecolor=self.axcolor),
            plt.axes([0.65, 0.15, 0.25, 0.03], facecolor=self.axcolor),
            plt.axes([0.25, 0.085, 0.10, 0.03], facecolor=self.axcolor),
            plt.axes([0.25, 0.045, 0.10, 0.03], facecolor=self.axcolor)

            ]
        
        self.slider = [Slider(ax=self.slider_axes[0],label='', valmin=0, valmax=2000, valinit=100),
                       Slider(ax=self.slider_axes[1],label='', valmin=0, valmax=90, valinit=45),
                       Slider(ax=self.slider_axes[2],label='', valmin=0, valmax=100, valinit=0),
                       Slider(ax=self.slider_axes[3],label='', valmin=0, valmax=360, valinit=0)]
        self.slider[0]._handle.set_marker('s')  
        self.slider[1]._handle.set_marker('s')  

        self.v0_ax = plt.axes([0.59, 0.20, 0.05, 0.03])
        self.v0_input = TextBox(self.v0_ax, 'Initial Velocity (m/s): ', initial='100')

        self.theta_ax = plt.axes([0.59, 0.15, 0.05, 0.03])
        self.theta_input = TextBox(self.theta_ax, 'angle (°): ', initial='45')

        self.w_speed_ax = plt.axes([0.19, 0.085, 0.05, 0.03])
        self.w_speed_input = TextBox(self.w_speed_ax, 'Speed (m/s): ', initial='0')

        self.w_angle_ax = plt.axes([0.19, 0.045, 0.05, 0.03])
        self.w_angle_input = TextBox(self.w_angle_ax, 'Direction (°): ', initial='0')
        plt.figtext(0.1, 0.08, 'W\nI\nN\nD', fontsize=8, color= 'indianred', fontweight='bold', ha='center',va='center', bbox ={'facecolor':'antiquewhite', 'pad':5, 'linewidth':0})        


        self.launch_ax = plt.axes([0.55, 0.03, 0.1, 0.04])
        self.launch_btn = Button(self.launch_ax, 'Launch Projectile', color='lawngreen')

        self.reset_ax = plt.axes([0.7, 0.03, 0.1, 0.04])
        self.reset_btn = Button(self.reset_ax, 'RESET FIGURE', color='red')

        self.mass_ax = plt.axes([0.59, 0.09, 0.05, 0.03])
        self.mass_input = TextBox(self.mass_ax, 'Mass (kg): ', initial='0.1')
        
        self.r_ax = plt.axes([0.74, 0.09, 0.05, 0.03])
        self.r_input = TextBox(self.r_ax, 'Radius (m): ', initial='0.05')

        self.angle_shower_ax = plt.axes([0.36, 0.03, 0.1, 0.1])
        self.angle_shower_ax.set_xlim(-1.2, 1.2)
        self.angle_shower_ax.set_ylim(-1.2, 1.2)
        self.angle_shower_ax.set_aspect('equal')
        circle = patches.Circle((0, 0), 1, fill=True, facecolor='white', edgecolor= 'black')
        self.angle_shower_ax.add_patch(circle)
        self.angle_line, = self.angle_shower_ax.plot([0, 1], [0, 0], 'r-', linewidth=2)
        self.angle_shower_ax.axis("off")

        self.gax = plt.axes([0.127, 0.145, 0.1, 0.07])
        self.g_sel = RadioButtons(self.gax, ('Constant', 'Proportional'))
        plt.figtext(0.142, 0.22, 'Gravity Type', fontsize=10, fontweight='bold')     
        
        self.arax = plt.axes([0.277, 0.145, 0.1, 0.07])
        plt.figtext(0.271, 0.22, 'Air Resistance Type', fontsize=10, fontweight='bold')        
        self.ar_sel = RadioButtons(self.arax, ('None' , 'Constant', 'Proportional'))

        for slider in self.slider:
            slider.on_changed(self.val_update)
        
        self.v0_input.on_submit(self.v0_update)
        self.theta_input.on_submit(self.theta_update)

        self.w_speed_input.on_submit(self.w_speed_update)
        self.w_angle_input.on_submit(self.w_angle_update)

        self.launch_btn.on_clicked(self.launch)
        self.reset_btn.on_clicked(self.reset)

        self.mass_input.on_submit(self.mass_update)
        self.r_input.on_submit(self.r_update)

        self.g_sel.on_clicked(self.radio_update)
        self.ar_sel.on_clicked(self.radio_update)

        self.decor()

    def gravity(self, y):
        if hasattr(self, 'g_type') and self.g_type == "Prop":
            return c.g0.value*(c.R_earth.value/(c.R_earth.value + y))**2
        else:
            return c.g0.value
        
    def density(self, y):
        y = np.clip(y, -5000, 81000) 
        idx = np.abs(self.alt - y).argmin()
        return self.density_table[idx]
    
    def drag(self,speed):
        mach = speed/340
        if mach < 0.55:
            return 0.47       # Subcritical (high drag)
        elif mach < 0.8:
            return 0.12       # Supercritical (low drag)
        elif mach < 0.9:
            return 0.12 + (mach-0.8)*1.3  # 0.12 → 0.25
        elif mach < 1.0:
            return 0.25 + (mach-0.9)*2.5  # 0.25 → 0.50
        elif mach < 1.5:
            return 0.50 - (mach-1.0)*0.16 # 0.50 → 0.42
        elif mach < 3.0:
            return 0.42 - (mach-1.5)*0.09 # 0.42 → 0.28
        else:
            return 0.28 - (mach-3.0)*0.05 # 0.28 → 0.18 at Mach 5
        
    def ar(self,v,y):
        if hasattr(self, 'ar_type') and self.ar_type == "Prop":
            self.Cd = self.drag(v)
            self.rho = self.density(y)

        elif hasattr(self, 'ar_type') and self.ar_type == "Constant":
            self.Cd = 0.5
            self.rho = 1.3
            
        else:
            self.Cd = 0
            self.rho = 0
        return 0.5 * self.rho * self.Cd *(np.pi* self.r **2)

    def motion_eqn(self, v0, theta, w_speed, w_angle, m, dt, t_max):
        v0, theta, w_speed, w_angle, m, dt, t_max = map(np.float64, [v0, theta, w_speed, w_angle, m, dt, t_max])

        theta = np.radians(theta)
        w_theta = np.radians(w_angle)
        vx = v0 * np.cos(theta) + w_speed * np.cos(w_theta)
        vy = v0 * np.sin(theta) + w_speed * np.sin(w_theta)
        x = 0
        y = 0
        t = 0
        time = [t]
        x_values = [x]
        y_values = [y]
        vx_values = [vx]
        vy_values = [vy]
        

        while t < t_max and y >= 0:
            
            g = self.gravity(y)
            v = np.sqrt(vx**2 + vy**2)
            k = self.ar(v,y)

            Frx = -k* vx * v
            Fry = -k * vy * v
            ax = Frx/m
            ay = -g + Fry/m

            vx += ax * dt
            vy += ay * dt
            x += vx * dt
            y += vy * dt

            t += dt
            time.append(t)
            x_values.append(x)
            y_values.append(y)
            vx_values.append(vx)
            vy_values.append(vy)

        return time, x_values, y_values, vx_values, vy_values
    
    def curve(self):
        self.time, self.x, self.y, self.vx, self.vy = self.motion_eqn(
            self.v0, self.theta, self.w_speed, self.w_angle, self.m, self.dt, self.t_max
        )
    
    def ani(self):
        if hasattr(self, 'animation') and self.animation is not None:
            try:
                self.animation.event_source.stop()
                self.animation._stop()
            except (AttributeError, Exception):
                pass
        y_max = max(self.y) if len(self.y) > 0 and max(self.y) > 0 else 10
        x_max = max(self.x) if len(self.x) > 0 and max(self.x) > 0 else 50
        self.ax.set_xlim(min(self.x) * 1.1 ,x_max * 1.1)
        self.ax.set_ylim(min(self.y) ,y_max * 1.1)
        self.ax.grid(True)
        self.ax.set_xlabel("Horizontal distance (m)")
        self.ax.set_ylabel("Vertical distance (m)")
        self.ax.set_title("Realistic Projectile Motion", size='20', fontweight='bold', color = 'salmon')
        self.line, = self.ax.plot([], [])
        self.ball, = self.ax.plot([], [], 'ro', color= 'orange', markersize=8)
        self.animation = animation.FuncAnimation(self.fig, self.ani_update, frames=200, interval=20, blit=False, repeat=False)

    def ani_update(self,frame):
        if len(self.x) > 0:
            if frame == 199:  
                progress = len(self.x) - 1
            else:
                t = frame / 199
                progress = int(len(self.x) * (10*t + t**3))  
                progress = min(progress, len(self.x) - 1)            
            
            self.line.set_data(self.x[:progress], self.y[:progress])
            self.ball.set_data([self.x[progress]], [self.y[progress]])
            

        return (self.line, self.ball)
    
    def val_update(self, val):
        self.v0 = np.float64(round(self.slider[0].val, 0))
        self.theta = np.float64(round(self.slider[1].val, 2))
        self.w_speed = np.float64(round(self.slider[2].val,1))
        self.w_angle = np.float64(round(self.slider[3].val,2))
        self.angle_line.set_data([0, np.cos(np.radians(self.w_angle))], [0, np.sin(np.radians(self.w_angle))])
        self.fig.canvas.draw_idle()

        self.t_max = np.float64(10 + self.v0)
        self.v0_input.set_val(str(int(self.v0)))
        self.theta_input.set_val(str(int(self.theta)))
        self.w_speed_input.set_val(str(int(self.w_speed)))
        self.w_angle_input.set_val(str(int(self.w_angle)))
    
    def v0_update(self, text):
        try:
            self.v0 = np.float64(text)
            self.slider[0].set_val(self.v0)
            if self.v0<= 0:
                self.v0 = 1
                self.v0_input.set_val("1")
            elif self.v0 >= 2000:
                self.v0 = 2000
                self.v0_input.set_val("2000")

        except ValueError:
            self.v0 = 1
            self.v0_input.set_val("1")
        self.t_max = np.float64(10 + self.v0)
        #Made by Saran Kumar 2025

    def theta_update(self, text):
        try:
            self.theta = np.float64(text)
            self.slider[1].set_val(self.theta)
            if self.theta<= 0:
                self.theta = 0
                self.theta_input.set_val("0")
            elif self.theta >= 90:
                self.theta = 90
                self.theta_input.set_val("90")

        except ValueError:
            self.theta = 45
            self.theta_input.set_val("45")
    
    def w_speed_update(self, text):
        try:
            self.w_speed = np.float64(text)
            self.slider[2].set_val(self.w_speed)
            if self.w_speed<= 0:
                self.w_speed = 0
                self.w_speed_input.set_val("0")
            elif self.w_speed >= 100:
                self.w_speed = 100
                self.w_speed_input.set_val("100")

        except ValueError:
            self.w_speed = 0
            self.w_speed_input.set_val("0")

    def w_angle_update(self, text):
        try:
            self.w_angle = np.float64(text)
            self.slider[3].set_val(self.w_angle)
            if self.w_angle<= 0:
                self.w_angle = 0
                self.w_angle_input.set_val("0")
            elif self.w_angle >= 360:
                self.w_angle = 360
                self.w_angle_input.set_val("360")

        except ValueError:
            self.w_angle = 0
            self.w_angle_input.set_val("0")

    def mass_update(self, text):
        try:
            self.m = np.float64(text)
            if self.m<= 0.1:
                self.m = 0.1
                self.mass_input.set_val("0.1")
            elif self.m >= 5:
                self.m = 5
                self.mass_input.set_val("5")

        except ValueError:
            self.m = 0.01
            self.mass_input.set_val("0.01")
    
    def r_update(self, text):
        try:
            self.r = np.float64(text)
            if self.r<= 0:
                self.r = 0.01
                self.r_input.set_val("0.01")
            elif self.r >= 1:
                self.r = 1
                self.r_input.set_val("1")

        except ValueError:
            self.r = 0.01
            self.r_input.set_val("0.01") 
    
    def radio_update(self,label):
        g_type = self.g_sel.value_selected
        if g_type == "Constant":
            self.g_type = 'Constant'
        elif g_type == "Proportional":
            self.g_type = 'Prop'

        ar_type = self.ar_sel.value_selected
        if ar_type == "Constant":
            self.ar_type = 'Constant'
        elif ar_type == "Proportional":
            self.ar_type = 'Prop'
        else:
            self.ar_type = 'None'

    def launch(self,event):
        if hasattr(self, 'animation') and self.animation is not None:
            if hasattr(self.animation, 'event_source') and self.animation.event_source is not None:
                self.animation.event_source.stop()
    
        self.curve()
        self.ani()
        self.fig.canvas.draw_idle()
    
    def reset(self, event):
        self.ax.clear()
        self.ax.grid(True)
        self.ax.set_xlabel("Horizontal distance (m)")
        self.ax.set_ylabel("Vertical distance (m)")
        self.ax.set_title("Realistic Projectile Motion")
        self.fig.canvas.draw_idle()

    def decor(self):
        self.wind_frame_ax = plt.axes([0.1, 0.028, 0.35, 0.1])
        self.wind_frame_ax.patch.set_alpha(0)
        self.wind_frame_ax.spines['top'].set(color='indianred',linewidth = 1)
        self.wind_frame_ax.spines['right'].set(color='indianred',linewidth = 1)
        self.wind_frame_ax.spines['bottom'].set(color='indianred',linewidth = 1)
        self.wind_frame_ax.spines['left'].set(color='indianred',linewidth = 1)
        self.wind_frame_ax.set_xticks([])
        self.wind_frame_ax.set_yticks([])

        self.radio_frame_ax = plt.axes([0.1, 0.135, 0.3, 0.12])
        self.radio_frame_ax.patch.set_alpha(0)
        self.radio_frame_ax.spines['top'].set(color='darkorange',linewidth = 1)
        self.radio_frame_ax.spines['right'].set(color='darkorange',linewidth = 1)
        self.radio_frame_ax.spines['bottom'].set(color='darkorange',linewidth = 1)
        self.radio_frame_ax.spines['left'].set(color='darkorange',linewidth = 1)
        self.radio_frame_ax.set_xticks([])
        self.radio_frame_ax.set_yticks([])

        self.proj_frame_ax = plt.axes([0.473, 0.135, 0.458, 0.12])
        self.proj_frame_ax.patch.set_alpha(0)
        self.proj_frame_ax.spines['top'].set(color='saddlebrown',linewidth = 1)
        self.proj_frame_ax.spines['right'].set(color='saddlebrown',linewidth = 1)
        self.proj_frame_ax.spines['bottom'].set(color='saddlebrown',linewidth = 1)
        self.proj_frame_ax.spines['left'].set(color='saddlebrown',linewidth = 1)
        self.proj_frame_ax.set_xticks([])
        self.proj_frame_ax.set_yticks([])

        self.big_frame_ax = plt.axes([0.08, 0.016, 0.86, 0.248])
        self.big_frame_ax.patch.set_alpha(0)
        self.big_frame_ax.spines['top'].set(color='burlywood',linewidth = 2)
        self.big_frame_ax.spines['right'].set(color='burlywood',linewidth = 2)
        self.big_frame_ax.spines['bottom'].set(color='burlywood',linewidth = 2)
        self.big_frame_ax.spines['left'].set(color='burlywood',linewidth = 2)
        self.big_frame_ax.set_xticks([])
        self.big_frame_ax.set_yticks([])
        
motion = Motion()
motion.setup()
plt.show()

