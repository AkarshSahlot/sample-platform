import os
import re

def check_file_content(path, pattern, description):
    if not os.path.exists(path):
        print(f"[FAIL] {description}: File '{path}' not found.")
        return False
    
    with open(path, 'r') as f:
        content = f.read()
        if re.search(pattern, content):
            print(f"[PASS] {description}: Found pattern '{pattern}' in '{path}'.")
            return True
        else:
            print(f"[FAIL] {description}: Pattern '{pattern}' NOT found in '{path}'.")
            return False

def verify_structure():
    print("=== Verifying Structure and Content ===\n")
    
    # 1. AI-Friendly Testing
    check_file_content(
        'mod_test/models.py', 
        r'artifact_path\s*=\s*Column', 
        "AI-Friendly Testing (Model)"
    )
    check_file_content(
        'install/ci-vm/ci-linux/ci/runCI', 
        r'ccextractor_wrapper\.sh', 
        "AI-Friendly Testing (CI Logic)"
    )

    # 2. Never Worked State
    check_file_content(
        'mod_regression/models.py', 
        r'class RegressionTestStatus\(DeclEnum\):', 
        "Never Worked State (Enum)"
    )
    check_file_content(
        'mod_regression/forms.py', 
        r'RegressionTestStatus', 
        "Never Worked State (Form)"
    )

    # 3. Frontend Test Definition (Clone)
    check_file_content(
        'mod_regression/controllers.py', 
        r'@mod_regression\.route\(\'/test/<regression_id>/clone\'', 
        "Frontend Clone Route"
    )
    
    # 4. Bisect Functionality
    if os.path.isdir('mod_bisect'):
        print("[PASS] Bisect Module: Directory 'mod_bisect' exists.")
    else:
        print("[FAIL] Bisect Module: Directory 'mod_bisect' MISSING.")

    check_file_content(
        'mod_bisect/models.py', 
        r'class BisectJob\(Base\):', 
        "Bisect Model"
    )
    check_file_content(
        'run.py', 
        r'app\.register_blueprint\(mod_bisect\)', 
        "Bisect Blueprint Registration"
    )

    # 5. Expand Test Suite
    if os.path.exists('scripts/seed_tests.py'):
        print("[PASS] Expand Test Suite: 'scripts/seed_tests.py' exists.")
    else:
        print("[FAIL] Expand Test Suite: 'scripts/seed_tests.py' MISSING.")

    print("\n=== Verification Complete ===")

if __name__ == "__main__":
    verify_structure()
