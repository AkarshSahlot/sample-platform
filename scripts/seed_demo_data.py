from __future__ import annotations
import os
import sys

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from database import create_session
from mod_auth.models import User, Role
from mod_regression.models import Category, RegressionTest, InputType, OutputType, RegressionTestStatus, RegressionTestOutput
from mod_sample.models import Sample, Tag, ExtraFile, ForbiddenExtension, ForbiddenMimeType, Issue
from mod_home.models import CCExtractorVersion, GeneralData
from mod_upload.models import Upload, Platform, QueuedSample, UploadLog, FTPCredentials
from mod_test.models import Test, Fork, TestProgress, TestResult, TestResultFile, TestPlatform, TestType, TestStatus
from mod_customized.models import TestFork, CustomizedTest
from mod_bisect.models import BisectJob
from config import DATABASE_URI

def seed():
    session = create_session(DATABASE_URI)
    
    # 1. Create Admin User
    admin = User.query.filter_by(email='admin@example.com').first()
    if not admin:
        admin = User(name='Admin', email='admin@example.com', password=User.generate_hash('password123'), role=Role.admin)
        session.add(admin)
        print("Created admin user: admin@example.com / password123")
    else:
        print("Admin user already exists.")

    # 2. Create CCExtractor Version
    version = CCExtractorVersion.query.first()
    if not version:
        version = CCExtractorVersion('v0.94', '2023-01-01T00:00:00Z', 'CommitHash')
        session.add(version)
        print("Created demo CCExtractor version.")

    # 3. Create Sample
    sample = Sample.query.first()
    if not sample:
        sample = Sample(sha='8476de6f8da01fb25c6f662581c7f551', extension='ts', original_name='demo_video.ts')
        session.add(sample)
        print("Created demo sample.")

    # 4. Create Category
    category = Category.query.first()
    if not category:
        category = Category(name='General', description='General regression tests')
        session.add(category)
        print("Created demo category.")

    session.commit() # Commit to get IDs

    # 5. Create Regression Test
    test = RegressionTest.query.first()
    if not test:
        test = RegressionTest(
            sample_id=sample.id,
            command='-out=txt',
            input_type=InputType.file,
            output_type=OutputType.file,
            category_id=category.id,
            expected_rc=0,
            description='Demo regression test'
        )
        session.add(test)
        # Relationship needs to be handled properly
        category.regression_tests.append(test)
        print("Created demo regression test.")

    # 6. General Data
    last_commit = GeneralData.query.filter_by(key='last_commit').first()
    if not last_commit:
        session.add(GeneralData('last_commit', 'abcdef1234567890'))
        print("Set last_commit general data.")

    session.commit()
    print("Seeding complete.")

if __name__ == '__main__':
    seed()
