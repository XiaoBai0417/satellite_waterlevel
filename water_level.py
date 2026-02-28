import os
import glob
import numpy as np
import pandas as pd
import rasterio
from rasterio.transform import from_origin

# ==========================================
# Part 1: Generate Mock Data (for testing)
# ==========================================
def create_mock_data(tif_path, csv_dir, num_csvs=3):
    # 1. Generate a mock binary TIF file (100x100 pixels)
    # Assume top-left longitude/latitude is (100.0, 40.0), resolution is 0.01 degrees
    transform = from_origin(100.0, 40.0, 0.01, 0.01)
    # Randomly generate a binary matrix of 0s and 1s
    tif_data = np.random.choice([0, 1], size=(100, 100)).astype(rasterio.uint8)
    
    with rasterio.open(
        tif_path, 'w', driver='GTiff',
        height=tif_data.shape[0], width=tif_data.shape[1],
        count=1, dtype=tif_data.dtype,
        crs='+proj=latlong', transform=transform,
    ) as dst:
        dst.write(tif_data, 1)
    print(f"Mock TIF data generated: {tif_path}")

    # 2. Generate mock CSV files
    os.makedirs(csv_dir, exist_ok=True)
    for i in range(num_csvs):
        # Randomly generate longitudes, latitudes within the TIF range, and random elevations
        # Longitude range: 100.0 ~ 101.0, Latitude range: 39.0 ~ 40.0
        lons = np.random.uniform(100.0, 101.0, 50)
        lats = np.random.uniform(39.0, 40.0, 50)
        elevs = np.random.uniform(500, 2000, 50) # Elevation 500~2000m
        
        # Assume the first three columns of the CSV are: longitude, latitude, elevation (no header)
        df = pd.DataFrame({'lon': lons, 'lat': lats, 'elev': elevs})
        # We can also add other attribute columns
        df['attr1'] = np.random.randint(1, 10, 50)
        
        csv_path = os.path.join(csv_dir, f'points_data_{i+1}.csv')
        df.to_csv(csv_path, index=False, header=False)
    print(f"Successfully generated {num_csvs} mock CSV files in directory: {csv_dir}\n")

# ==========================================
# Part 2: Core Processing Logic
# ==========================================
def calculate_average_elevation(tif_path, csv_dir):
    # Get all CSV files
    csv_files = glob.glob(os.path.join(csv_dir, "*.csv"))
    if not csv_files:
        print("No CSV files found.")
        return
    
    valid_elevations = [] # List to store all valid elevation values

    # Open the TIF file
    with rasterio.open(tif_path) as src:
        # Read the array data of the first band
        band1 = src.read(1)
        # Get the height and width boundaries of the TIF to prevent out-of-bounds errors
        height, width = band1.shape
        
        # Iterate through and process each CSV file
        for csv_file in csv_files:
            # Read CSV, assuming no header, first three columns are lon, lat, elev
            # If your data has a header, change header=None to header=0 and access by column names
            df = pd.read_csv(csv_file, header=None)
            
            lons = df.iloc[:, 0].values
            lats = df.iloc[:, 1].values
            elevs = df.iloc[:, 2].values
            
            # Convert longitudes and latitudes to image rows and columns in bulk
            # Use src.index() to convert geographic coordinates to pixel coordinates
            for lon, lat, elev in zip(lons, lats, elevs):
                row, col = src.index(lon, lat)
                
                # Check if the calculated row and column indices are within the image boundaries
                if 0 <= row < height and 0 <= col < width:
                    pixel_value = band1[row, col]
                    
                    # If the pixel value is 1, record the elevation of this point
                    if pixel_value == 1:
                        valid_elevations.append(elev)

    # Calculate final statistics
    if len(valid_elevations) > 0:
        avg_elevation = np.mean(valid_elevations)
        print(f"--- Statistics ---")
        print(f"Checked a total of {len(csv_files)} CSV files.")
        print(f"Found {len(valid_elevations)} points falling within TIF pixels with a value of 1.")
        print(f"The average elevation of these points is: {avg_elevation:.2f} meters")
    else:
        print("No points found falling within the area where the pixel value is 1.")

# ==========================================
# Execute Main Function
# ==========================================
if __name__ == "__main__":
    # Define test paths
    MY_TIF_PATH = "mock_binary_mask.tif"
    MY_CSV_DIR = "./mock_csv_data"
    
    # 1. Generate data
    create_mock_data(MY_TIF_PATH, MY_CSV_DIR)
    
    # 2. Statistical processing
    calculate_average_elevation(MY_TIF_PATH, MY_CSV_DIR)