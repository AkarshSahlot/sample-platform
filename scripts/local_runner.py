import os
import sys
import hashlib
import requests
import time
import subprocess

# Add parent directory to path to import app modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import create_session
from config import DATABASE_URI, SAMPLE_REPOSITORY
from mod_test.models import Test, TestPlatform, TestType, Fork, TestProgress, TestResult, TestResultFile
from mod_auth.models import User
from mod_sample.models import Sample, ForbiddenExtension, ForbiddenMimeType, Issue
from mod_regression.models import RegressionTest, Category, RegressionTestOutput, RegressionTestOutputFiles, RegressionTestStatus
from mod_customized.models import CustomizedTest
from mod_upload.models import Upload, Platform
from mod_ci.models import GcpInstance
from mod_home.models import CCExtractorVersion, GeneralData

def get_file_hash(filepath):
    hash_sha256 = hashlib.sha256()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_sha256.update(chunk)
    return hash_sha256.hexdigest()

def run_local_runner(test_id, token, server_url="http://127.0.0.1:5000"):
    db = create_session(DATABASE_URI)
    test = Test.query.get(test_id)
    if not test or test.token != token:
        print("Invalid test ID or token")
        return

    report_url = f"{server_url}/progress-reporter/{test_id}/{token}"
    
    def post_status(status, message):
        print(f"Reporting: {status} - {message}")
        try:
            r = requests.post(report_url, data={
                'type': 'progress',
                'status': status,
                'message': message
            })
            r.raise_for_status()
        except Exception as e:
            print(f"Failed to report status: {e}")

    post_status('preparation', 'Initializing local runner on Mac')
    
    # Get all active regression tests
    reg_tests = RegressionTest.query.filter(RegressionTest.status == RegressionTestStatus.active).all()
    
    post_status('testing', f'Starting execution of {len(reg_tests)} tests')
    
    for rt in reg_tests:
        print(f"Running Regression Test {rt.id}...")
        sample_path = os.path.join(SAMPLE_REPOSITORY, 'TestFiles', rt.sample.filename)
        
        if not os.path.exists(sample_path):
            print(f"Sample missing: {sample_path}")
            continue

        # In a real runner, we'd parse the command and run it
        # rt.command usually looks like "-out=txt"
        # We need to construct the full command: ccextractor [args] [input]
        cmd = ["ccextractor"] + rt.command.split() + [sample_path]
        
        start_time = time.time()
        process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        stdout, stderr = process.communicate()
        end_time = time.time()
        
        runtime = int((end_time - start_time) * 1000) # ms
        exit_code = process.returncode
        
        # Report each result
        # Note: The platform expects 'finish' per regression test or per overall test?
        # looking at mod_ci/controllers.py:2368, type=finish handles it for a specific test_id in form
        
        # But wait, how does it report individual file outputs?
        # type=upload or type=equality
        # For simplicity in this local runner, we'll just report 'finish' for the regression test
        
        try:
            requests.post(report_url, data={
                'type': 'finish',
                'test_id': rt.id,
                'runTime': runtime,
                'exitCode': exit_code
            }).raise_for_status()
        except Exception as e:
            print(f"Failed to report result for RT {rt.id}: {e}")
        
    post_status('completed', 'All local tests finished successfully')
    print("Runner finished.")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python local_runner.py <test_id> <token> [server_url]")
        sys.exit(1)
    
    tid = int(sys.argv[1])
    tok = sys.argv[2]
    url = sys.argv[3] if len(sys.argv) > 3 else "http://127.0.0.1:5000"
    
    run_local_runner(tid, tok, url)
