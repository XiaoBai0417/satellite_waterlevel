import numpy as np
import matplotlib.pyplot as plt
from shapely.geometry import box, MultiPoint

def generate_large_scale_geometries(num_rects=50, num_hulls=40, max_range=1000):
    """
    Generate a large number of random rectangles and convex hulls within a large scale area.
    """
    np.random.seed(42) # Fix random seed for reproducibility
    
    rectangles = []
    # 1. Randomly generate a large number of rectangles
    for _ in range(num_rects):
        # Randomly generate the bottom-left coordinates of the rectangle
        minx = np.random.uniform(0, max_range * 0.9)
        miny = np.random.uniform(0, max_range * 0.9)
        # Randomly generate the width and height of the rectangle (e.g., between 20 and 150)
        width = np.random.uniform(20, 150)
        height = np.random.uniform(20, 150)
        
        rect = box(minx, miny, minx + width, miny + height)
        rectangles.append(rect)
    
    hulls = []
    # 2. Randomly generate a large number of convex hulls
    for _ in range(num_hulls):
        # First, randomly determine the center point of the convex hull
        center_x = np.random.uniform(0, max_range)
        center_y = np.random.uniform(0, max_range)
        
        # Generate a cluster of normally distributed scatter points around the center
        # loc=[center_x, center_y] is the center, scale=40 is the dispersion, size=(20, 2) creates 20 2D points
        points = np.random.normal(loc=[center_x, center_y], scale=40, size=(20, 2))
        
        # Calculate the convex hull of this point cluster
        hull = MultiPoint(points).convex_hull
        hulls.append(hull)
        
    return rectangles, hulls

def calculate_intersections(rectangles, hulls):
    """
    Calculate the intersection areas between the rectangle set and the convex hull set.
    """
    intersections = []
    
    for rect in rectangles:
        for hull in hulls:
            # Check for intersection first to improve performance
            if rect.intersects(hull):
                inter_geom = rect.intersection(hull)
                # Ensure the intersection is a polygon with area (not just a touching point/line)
                if not inter_geom.is_empty and inter_geom.area > 0:
                    intersections.append(inter_geom)
                    
    return intersections

def plot_large_scale_geometries(rectangles, hulls, intersections, max_range):
    """
    Visualize the large-scale geometries using matplotlib.
    """
    fig, ax = plt.subplots(figsize=(10, 10))
    
    # Plot rectangles (blue, low opacity)
    for i, rect in enumerate(rectangles):
        x, y = rect.exterior.xy
        label = 'Rectangles' if i == 0 else ""
        ax.plot(x, y, color='blue', linewidth=1, alpha=0.5, label=label)
        ax.fill(x, y, color='blue', alpha=0.05)
        
    # Plot convex hulls (green, low opacity)
    for i, hull in enumerate(hulls):
        x, y = hull.exterior.xy
        label = 'Convex Hulls' if i == 0 else ""
        ax.plot(x, y, color='green', linewidth=1, linestyle='--', alpha=0.5, label=label)
        ax.fill(x, y, color='green', alpha=0.05)

    # Plot intersections (red, higher opacity to highlight)
    for i, inter in enumerate(intersections):
        label = 'Intersections' if i == 0 else ""
        if inter.geom_type == 'Polygon':
            x, y = inter.exterior.xy
            ax.fill(x, y, color='red', alpha=0.6, label=label)
        elif inter.geom_type == 'MultiPolygon':
            for j, geom in enumerate(inter.geoms):
                sub_label = label if j == 0 else ""
                x, y = geom.exterior.xy
                ax.fill(x, y, color='red', alpha=0.6, label=sub_label)

    ax.set_xlim(0, max_range)
    ax.set_ylim(0, max_range)
    ax.set_aspect('equal')
    ax.set_title("Large Scale: Rectangles and Convex Hulls Intersection")
    ax.legend(loc='upper right')
    plt.grid(True, linestyle=':', alpha=0.6)
    plt.show()

if __name__ == "__main__":
    # You can modify the generated quantities and range size here
    NUM_RECTS = 50
    NUM_HULLS = 40
    MAX_RANGE = 1000

    print(f"Generating {NUM_RECTS} rectangles and {NUM_HULLS} convex hulls, coordinate range 0~{MAX_RANGE}...")
    rects, convex_hulls = generate_large_scale_geometries(NUM_RECTS, NUM_HULLS, MAX_RANGE)
    
    print("Calculating intersection regions...")
    intersection_geoms = calculate_intersections(rects, convex_hulls)
    
    print(f"Calculation complete! Total number of intersection regions found: {len(intersection_geoms)}")
    
    print("Plotting results (close the pop-up image window to exit the program)...")
    plot_large_scale_geometries(rects, convex_hulls, intersection_geoms, MAX_RANGE)