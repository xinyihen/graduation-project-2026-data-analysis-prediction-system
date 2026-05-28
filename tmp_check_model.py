import pickle
import sys

# 用 pickle 替代 joblib，避免 OpenBLAS 内存问题
with open('C:\\Users\\86183\\project\\project\\algorithm\\train\\models\\random_forest.joblib', 'rb') as f:
    data = pickle.load(f)

import numpy as np
np.set_printoptions(linewidth=200, precision=6)

if isinstance(data, dict):
    for k, v in data.items():
        cls = type(v).__name__
        if hasattr(v, 'feature_importances_'):
            print(f"model key: {k}, type: {cls}")
            print(f"  importances: {v.feature_importances_}")
        elif cls == 'list':
            print(f"{k} (list of {len(v)}): {v[:30]}")
        else:
            print(f"{k}: {cls}")
        if hasattr(v, 'feature_names_in_'):
            print(f"  feature_names_in_: {v.feature_names_in_}")
elif hasattr(data, 'feature_importances_'):
    print("importances:", data.feature_importances_)

print("\ndone")
sys.stdout.flush()
