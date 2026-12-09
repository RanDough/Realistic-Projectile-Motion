# Projectile Motion Simulation

This is a Python simulation of projectile motion with realistic physics including different parameters,
made to showcase physics concepts to secondary school students. 
Being so, the calculations done by the simulation should not be used as an example for real-world projectiles.

## Physics & Numerical Method
The simulation solves the coupled differential equations of motion using **Euler numerical integration** with a high-precision time step of $\Delta t = 0.001\text{ s}$:

$$a_x = -\frac{k \cdot v \cdot v_x}{m}, \qquad a_y = -g(y) - \frac{k \cdot v \cdot v_y}{m}$$

where $k = \frac{1}{2}\rho(y) C_d(\text{Mach}) A$. To ensure smooth real-time animation without computational lag, atmospheric densities are pre-computed into a lookup table at initialization.

## Key Features
* **Multi-Regime Aerodynamic Drag:** Models quadratic air resistance ($F_d = \frac{1}{2}\rho v^2 C_d A$) with three selectable modes:
  * *None:* Ideal vacuum trajectory.
  * *Constant:* Fixed sea-level air density ($\rho = 1.3\text{ kg/m}^3$) and drag coefficient ($C_d = 0.5$).
  * *Proportional (Realistic):* Dynamically interpolates atmospheric density up to $81\text{ km}$ altitude using the **ICAO Standard Atmosphere (`ambiance`)** and adjusts $C_d$ dynamically across subcritical, transonic, and supersonic Mach regimes.
* **Variable Gravity:** Toggle between constant surface gravity ($g_0$) and an inverse-square altitude model: $g(y) = g_0 \left(\frac{R_E}{R_E + y}\right)^2$.
* **Vector Wind Modeling:** Incorporates wind speed and a $360^\circ$ directional vector with a live visual compass indicator.
* **Interactive GUI Dashboard:** Real-time parameter tuning via synchronized sliders, text inputs, and radio buttons for initial velocity ($0\text{–}2000\text{ m/s}$), launch angle, mass, projectile radius, and wind vectors.
  
## Installation
```bash
git clone https://github.com/RanDough/Realistic-Projectile-Motion.git
cd Realistic-Projectile-Motion
pip install -r requirements.txt
```

## Usage
```python
python Projectile_Sim.py
```

## Requirements
- Python 3.6+
- numpy
- matplotlib
- ambiance
- astropy

## License
MIT License - see [LICENSE](LICENSE) file for details
