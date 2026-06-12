with open(r"c:\Users\Sriram\OneDrive\Desktop\ML\Machine Failure Prediction using Sensor data\static\css\style.css", "r", encoding="utf-8") as f:
    lines = f.readlines()

for idx, line in enumerate(lines):
    if "loader" in line:
        print(f"Line {idx+1}: {line.strip()}")
