import boto3
import pandas as pd
import io
import os
from dotenv import load_dotenv
from botocore.exceptions import NoCredentialsError, PartialCredentialsError
from pathlib import Path
from utils import repo_path

load_dotenv()

ALERTS_FILE_IN_S3 = os.getenv('ALERTS_FILE', 'alerts_data.csv')
ALERTS_DETAILS_FILE_IN_S3 = os.getenv('ALERTS_DETAILS_FILE', 'alerts_detail.csv')

class DataManager:
    def __init__(self):
        self.bucket_name = os.getenv('BUCKET_NAME')
        self.access_key = os.getenv('ACCESS_KEY')
        self.secret_key = os.getenv('SECRET_KEY')
        self.data_dir = repo_path("data")
        self.data_dir.mkdir(parents=True, exist_ok=True)
        print(f"📁 Data directory initialized: {self.data_dir}")
        
    def read_from_s3(self, file_path):
        """Read a file from S3 and return as DataFrame"""
        ext = file_path.split('.')[-1].lower()
        
        try:
            print(f"🔄 Connecting to S3 bucket: {self.bucket_name}")
            s3_client = boto3.client('s3', 
                                   aws_access_key_id=self.access_key,
                                   aws_secret_access_key=self.secret_key)
            
            print(f"📥 Reading {file_path} from S3...")
            obj = s3_client.get_object(Bucket=self.bucket_name, Key=file_path)
            
            if ext == 'parquet':
                df = pd.read_parquet(io.BytesIO(obj['Body'].read()))
            else:
                df = pd.read_csv(io.BytesIO(obj['Body'].read()))
            
            print(f"✅ Successfully read {file_path}: {len(df)} rows, {len(df.columns)} columns")
            return df
            
        except FileNotFoundError:
            print(f"❌ File not found: {file_path}")
            return None
        except NoCredentialsError:
            print("❌ AWS credentials not available")
            return None
        except PartialCredentialsError:
            print("❌ Incomplete AWS credentials provided")
            return None
        except Exception as e:
            print(f"❌ Error reading file from S3: {e}")
            return None
    
    async def pull_latest_data(self):
        """Pull the latest alerts data from S3"""
        print(f"\n🔄 Starting data download from S3...")
        print(f"   Alerts file: {ALERTS_FILE_IN_S3}")
        print(f"   Details file: {ALERTS_DETAILS_FILE_IN_S3}")
        
        alerts_df = self.read_from_s3(ALERTS_FILE_IN_S3)
        alerts_details_df = self.read_from_s3(ALERTS_DETAILS_FILE_IN_S3)

        if alerts_df is None or alerts_details_df is None:
            raise Exception("❌ Failed to download data from S3")
        
        # Save locally for agents to access
        alerts_path = self.data_dir / "alerts_data.parquet"
        alerts_details_path = self.data_dir / "alerts_detail.parquet"

        print(f"\n💾 Saving data locally...")
        alerts_df.to_parquet(alerts_path)
        print(f"   ✅ Alerts: {alerts_path} ({alerts_path.stat().st_size:,} bytes)")
        
        alerts_details_df.to_parquet(alerts_details_path)
        print(f"   ✅ Details: {alerts_details_path} ({alerts_details_path.stat().st_size:,} bytes)")
        
        print(f"\n✅ Data successfully saved to {self.data_dir}\n")
        
        return alerts_df, alerts_details_df
    
    def get_local_data_paths(self):
        """Return paths to local data files"""
        return {
            'alerts': self.data_dir / "alerts_data.parquet",
            'alerts_details': self.data_dir / "alerts_detail.parquet"
        }