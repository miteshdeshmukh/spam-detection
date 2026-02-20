from mongodbconnection import MongoDBClient

try:
    mongo_client = MongoDBClient()
    
    print(" MongoDB Connection Successful!")
    print(f"Connected to database: {mongo_client.database_name}")
    
    collections = mongo_client.database.list_collection_names()
    print(f"Collections in database: {collections if collections else 'No collections yet'}")
    
except Exception as e:
    print(f"✗ Connection Failed: {str(e)}")
