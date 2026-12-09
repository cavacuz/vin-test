import os

# List all files in the project directory
for root, dirs, files in os.walk('/home/cavacuz/orca/workspaces/vin-test/albacore'):
    for f in files:
        print(os.path.join(root, f))
