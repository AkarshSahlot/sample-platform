import sys
import os

# Add parent directory to path
sys.path.append(os.getcwd())

import unittest.mock
sys.modules['magic'] = unittest.mock.MagicMock()
sys.modules['google'] = unittest.mock.MagicMock()
sys.modules['google.cloud'] = unittest.mock.MagicMock()
sys.modules['google.cloud.storage'] = unittest.mock.MagicMock()

from run import app
from mod_regression.models import RegressionTest, RegressionTestStatus
from mod_bisect.models import BisectJob

def verify():
    print("=== Verifying Feature Implementation ===\n")
    
    with app.app_context():
        # 1. Check AI-Friendly Testing (Route Existence)
        print("[1] AI-Friendly Testing:")
        rules = [str(r) for r in app.url_map.iter_rules()]
        artifact_route = any('artifact/<test_id>' in r for r in rules)
        if artifact_route:
            print("  [PASS] Route '/artifact/<test_id>/<regression_id>' found.")
        else:
            print("  [FAIL] Route '/artifact/...' NOT found in url_map.")
            
        # 2. Check "Never worked" State (Model Field)
        print("\n[2] 'Never worked' Test State:")
        if hasattr(RegressionTest, 'status'):
            print("  [PASS] RegressionTest model has 'status' field.")
            # Check Enum values
            if RegressionTestStatus.never_worked:
                 print("  [PASS] RegressionTestStatus enum has 'never_worked'.")
        else:
            print("  [FAIL] RegressionTest model missing 'status' field.")
            
        # 3. Check Frontend Clone (Route Existence)
        print("\n[3] Frontend Test Definition:")
        clone_route = any('clone' in r for r in rules)
        if clone_route:
             print("  [PASS] Route .../clone found.")
        else:
             print("  [FAIL] Clone route NOT found.")

        # 4. Check Bisect (Blueprint Registration)
        print("\n[4] Bisect Functionality:")
        if 'bisect' in app.blueprints:
            print("  [PASS] 'bisect' blueprint registered.")
        else:
            print("  [FAIL] 'bisect' blueprint NOT registered.")
            
        # 5. Check Expansion (Seed Script existence)
        print("\n[5] Expand Test Suite:")
        if os.path.exists('scripts/seed_tests.py'):
            print("  [PASS] scripts/seed_tests.py exists.")
        else:
             print("  [FAIL] scripts/seed_tests.py missing.")

    print("\n=== Verification Complete ===")

if __name__ == "__main__":
    verify()
