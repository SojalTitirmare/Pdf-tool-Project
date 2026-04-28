from pymongo import MongoClient

client = MongoClient("mongodb://127.0.0.1:27017/")
db = client["pdf_tool_db"]
processed_files = db["processed_files"]