import sys
import os
import json

# Add parent directory to path to import app modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from run import app, g
from mod_regression.models import RegressionTest, InputType, OutputType, Category, RegressionTestStatus
from mod_sample.models import Sample

def seed_tests(json_file):
    with app.app_context():
        with open(json_file, 'r') as f:
            data = json.load(f)
            
        print(f"Loading {len(data)} tests...")
        
        # Get default category
        category = Category.query.first()
        if not category:
            print("No category found. Creating 'Default'.")
            category = Category(name="Default", description="Default category")
            g.db.add(category)
            g.db.commit()
            
        for entry in data:
            # Find sample by SHA or create placeholder? 
            # Assuming sample exists for simplicity or we skip
            sample = Sample.query.filter(Sample.sha == entry['sample_sha']).first()
            if not sample:
                print(f"Skipping {entry['sample_sha']} - Sample not found")
                continue
                
            test = RegressionTest(
                sample_id=sample.id,
                command=entry['command'],
                input_type=InputType.file, # Defaulting for simplicity
                output_type=OutputType.file,
                category_id=category.id,
                expected_rc=0,
                status=RegressionTestStatus.active,
                description=entry.get('description', '')
            )
            g.db.add(test)
            category.regression_tests.append(test)
            
        g.db.commit()
        print("Done.")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python seed_tests.py <tests.json>")
        sys.exit(1)
    seed_tests(sys.argv[1])
