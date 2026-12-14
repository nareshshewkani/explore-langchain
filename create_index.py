import os
from dotenv import load_dotenv
from pinecone import Pinecone, ServerlessSpec

load_dotenv()

pc = Pinecone(api_key=os.environ.get("PINECONE_API_KEY"))

# Check if the index already exists
if pc.has_index(name=os.environ.get("PINECONE_INDEX_NAME")):
    print(f"Index '{os.environ.get('PINECONE_INDEX_NAME')}' already exists. Deleting and recreating it...")

    # Delete the existing index
    pc.delete_index(name=os.environ.get("PINECONE_INDEX_NAME"))


# Create a new index with the specified name and serverless spec
spec = ServerlessSpec(
    cloud="aws",
    region="us-east-1"
)

pc.create_index(
    name=os.environ.get("PINECONE_INDEX_NAME"),
    spec=spec,
    vector_type="dense",
    dimension=1024,
    metric="cosine"
)

print(f"Index '{os.environ.get('PINECONE_INDEX_NAME')}' created successfully.")