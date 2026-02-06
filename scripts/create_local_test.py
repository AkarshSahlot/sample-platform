import sys
import os

# Add parent directory to path to import app modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import create_session
from config import DATABASE_URI
from mod_test.models import Test, TestPlatform, TestType, Fork, TestProgress, TestResult, TestResultFile
from mod_auth.models import User
from mod_sample.models import Sample, ForbiddenExtension, ForbiddenMimeType, Issue
from mod_regression.models import RegressionTest, Category, RegressionTestOutput, RegressionTestOutputFiles
from mod_customized.models import CustomizedTest
from mod_upload.models import Upload, Platform
from mod_ci.models import GcpInstance
from mod_home.models import CCExtractorVersion, GeneralData

def create_test():
    db = create_session(DATABASE_URI)
    
    # Ensure a fork exists for local testing
    fork_url = "https://github.com/CCExtractor/ccextractor.git"
    fork = Fork.query.filter(Fork.github.like("%ccextractor/ccextractor.git")).first()
    if not fork:
        print("Creating default fork...")
        fork = Fork(fork_url)
        db.add(fork)
        db.commit()
    
    # Create a Test entry
    commit_hash = "local_demo_hash"
    
    # Check if there's already a pending test for this commit
    test = Test.query.filter(Test.commit == commit_hash, Test.platform == TestPlatform.mac).first()
    if test:
        print(f"Test already exists for {commit_hash} on mac. ID: {test.id}, Token: {test.token}")
        return test.id
    
    new_test = Test(
        platform=TestPlatform.mac,
        test_type=TestType.commit,
        fork_id=fork.id,
        branch="master",
        commit=commit_hash
    )
    
    db.add(new_test)
    db.commit()
    print(f"Created local test entry. ID: {new_test.id}, Token: {new_test.token}")
    return new_test.id

if __name__ == "__main__":
    create_test()
