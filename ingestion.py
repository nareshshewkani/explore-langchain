import os
from dotenv import load_dotenv
from langchain_unstructured import UnstructuredLoader
from langchain_text_splitters import CharacterTextSplitter
# from langchain_openai import OpenAI
from langchain_ollama import OllamaEmbeddings
from langchain_pinecone import PineconeVectorStore


load_dotenv()

if __name__ == '__main__':
    print("Ingesting...")

    loader = UnstructuredLoader(
        file_path="mediumblog1.txt",
        chunking_strategy="basic",
        max_characters=1000000
        )

    document = loader.load()

    print("Document loaded successfully.")
    # print(os.environ.get("PINECONE_API_KEY"))

    print("splitting document...")

    text_splitter = CharacterTextSplitter(
        separator="\n\n",
        chunk_size=1000,
        chunk_overlap=200
    )

    chunks = text_splitter.split_documents(document)
    print(f"Number of chunks created: {len(chunks)}")

    print("Creating embeddings...")
    embedding = OllamaEmbeddings(model="qwen3-embedding:0.6b")

    print("Creating Pinecone vector store...")
    PineconeVectorStore.from_documents(
        documents=chunks,
        embedding=embedding,
        index_name=os.environ.get("PINECONE_INDEX_NAME")  
    )

    print("Ingestion completed successfully.")