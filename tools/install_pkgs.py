"""Install packages needed for ML training."""
import subprocess, sys

packages = ["numpy", "pandas", "scikit-learn", "torch", "matplotlib"]
for pkg in packages:
    print(f"Installing {pkg}...")
    result = subprocess.run(
        [sys.executable, "-m", "pip", "install", pkg, "--user"],
        capture_output=True, text=True
    )
    if result.returncode == 0:
        print(f"  {pkg} installed OK")
    else:
        print(f"  FAILED: {result.stderr}")
