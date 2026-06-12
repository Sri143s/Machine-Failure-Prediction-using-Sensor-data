import joblib
import numpy as np
import os

print("Checking model_cm1.sav path...")
model_path = 'model_cm1.sav'
if os.path.exists(model_path):
    print("Model file exists. Size:", os.path.getsize(model_path))
    try:
        model = joblib.load(model_path)
        print("Model loaded successfully:", type(model))
        # Let's check with standard 9 features
        dummy_input = [12.0, 10.0, 21.0, 56.0, 89.0, 74.0, 32.0, 96.0, 55.0]
        prediction = model.predict([np.array(dummy_input)])
        print("Prediction succeeded! Result:", prediction)
    except Exception as e:
        print("Error during model load/prediction:", str(e))
else:
    print("Model file does not exist!")
