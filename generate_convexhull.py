import numpy as np
import matplotlib.pyplot as plt
from shapely.geometry import MultiPoint

def create_scatter_s_hull(num_points=16):
    """
    Generate a sparse scatter plot of an S-shaped curve with bent ends
    and calculate its convex hull.
    """
    # 1. Generate a small number of parameter points between -2.5 and 2.5
    # This range perfectly covers the transition of tanh from flat to sharp bends
    t = np.linspace(-2.5, 2.5, num_points)
    
    # 2. Use tanh to generate coordinates and stretch them in x and y directions
    x_local = t * 3.0
    y_local = np.tanh(t) * 4.0
    
    # 3. Apply a tilt angle to the S-shape (e.g., 30 degrees)
    angle = np.radians(30)
    x = x_local * np.cos(angle) - y_local * np.sin(angle)
    y = x_local * np.sin(angle) + y_local * np.cos(angle)
    
    # 4. Combine the points and calculate the convex hull
    points = np.column_stack((x, y))
    hull = MultiPoint(points).convex_hull
    
    return x, y, hull

def plot_scatter_s(x, y, hull):
    """
    Visualize the geometry using only scatter points, without a legend.
    """
    fig, ax = plt.subplots(figsize=(8, 8))
    
    # 1. Plot the convex hull (light green boundary and very faint fill)
    if hull.geom_type == 'Polygon':
        hx, hy = hull.exterior.xy
        ax.plot(hx, hy, color='#2ca02c', linestyle='--', linewidth=1.5)
        ax.fill(hx, hy, color='#2ca02c', alpha=0.08)

    # 2. Represent the S-curve using only scatter points (no connecting lines)
    # s=60 controls point size, zorder=5 ensures points are drawn above the hull
    ax.scatter(x, y, color='#1f77b4', s=60, zorder=5)
    
    # Keep the aspect ratio equal to prevent shape distortion
    ax.set_aspect('equal', adjustable='datalim')
    ax.set_title("Scatter S-Shape (Bent Ends) & Convex Hull")
    
    # No ax.legend() called to keep the visual clean
    plt.grid(True, linestyle=':', alpha=0.5)
    plt.show()

if __name__ == "__main__":
    # Run directly to see the clean scatter points and convex hull
    s_x, s_y, s_hull = create_scatter_s_hull(num_points=16)
    plot_scatter_s(s_x, s_y, s_hull)