import pandas as pd
from mongodbconnection import MongoDBClient

def upload_csv_to_mongodb(csv_file_path, collection_name="message"):
 
    try:
       
        print(f"Reading CSV file: {csv_file_path}")
        df = pd.read_csv(csv_file_path)
        print(f"CSV loaded successfully! Total records: {len(df)}")
        print(f"Columns: {list(df.columns)}")
        
      
        mongo_client = MongoDBClient()
        collection = mongo_client.database[collection_name]
        
      
        print(f"\nClearing existing data in collection '{collection_name}'...")
        collection.delete_many({})
        
     
        records = df.to_dict(orient='records')
        
       
        print(f"Uploading {len(records)} records to MongoDB...")
        result = collection.insert_many(records)
        
        print(f"✓ Successfully uploaded {len(result.inserted_ids)} records!")
        print(f"Collection: {collection_name}")
        print(f"Database: {mongo_client.database_name}")
        
     
        sample = collection.find_one()
        print(f"\nSample document: {sample}")
        
    except Exception as e:
        print(f"Error: {str(e)}")

if __name__ == "__main__":
    csv_path = "notebooks/spamham.csv"
    upload_csv_to_mongodb(csv_path)
