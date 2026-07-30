# tools_semantic.py
import os
import pandas as pd
import chromadb
from langchain.tools import tool
from chromadb.utils.embedding_functions import OpenAIEmbeddingFunction
from dotenv import load_dotenv

# Find absolute directories dynamically
current_dir = os.path.dirname(os.path.abspath(__file__))
root_src_dir = os.path.abspath(os.path.join(current_dir, ".."))

# Load using exact absolute paths
load_dotenv(dotenv_path=os.path.join(root_src_dir, ".env"))
load_dotenv(dotenv_path=os.path.join(root_src_dir, ".secrets"))

# Setup persistent storage directory
DB_PATH = os.path.join(root_src_dir, "chroma_db_storage")

# Initialize persistent client instead of Docker
chroma_client = chromadb.PersistentClient(path=DB_PATH)

embedding_func = OpenAIEmbeddingFunction(
    api_key="any value",
    api_base='https://k7uffyg03f.execute-api.us-east-1.amazonaws.com/prod/openai/v1',
    model_name="text-embedding-3-small",
    default_headers={"x-api-key": os.getenv('API_GATEWAY_KEY')}
)
collection = chroma_client.get_or_create_collection(
    name="co2_emissions_knowledge_base",
    embedding_function=embedding_func
)

# Seed dataset if collection is currently empty
if collection.count() == 0:
    csv_path = os.path.join(current_dir, "CO2 emission by countries.csv")
    if os.path.exists(csv_path):
        # Read dataset with pandas using Windows-1252 encoding found via file inspection
        df = pd.read_csv(csv_path, encoding="Windows-1252")
        
        # Filter for 21st-century values to optimize query speed and accuracy
        df_filtered = df[df['Year'] >= 2000].dropna(subset=['CO2 emission (Tons)'])
        
        documents = []
        metadatas = []
        ids = []
        
        for idx, row in df_filtered.iterrows():
            country = row['Country']
            year = int(row['Year'])
            emissions = row['CO2 emission (Tons)']
            density = row['Density(km2)'] if pd.notnull(row['Density(km2)']) else "N/A"
            
            doc_text = (
                f"In the year {year}, the total recorded CO2 emission for "
                f"{country} reached {emissions:,.2f} Tons. The population density "
                f"for this region is recorded as {density}."
            )
            
            documents.append(doc_text)
            metadatas.append({
                "country": country,
                "year": year,
                "emissions": float(emissions)
            })
            ids.append(f"co2_{idx}")
            
        # Batch upload to avoid request size limitations
        batch_size = 400
        for i in range(0, len(documents), batch_size):
            collection.add(
                documents=documents[i:i+batch_size],
                metadatas=metadatas[i:i+batch_size],
                ids=ids[i:i+batch_size]
            )

@tool
def search_environmental_knowledge_base(query: str) -> str:
    """
    Queries the persistent ChromaDB database containing global carbon dioxide (CO2) emission historical metrics.
    Use this tool to fetch context regarding global warming statistics and greenhouse gas trends by country.
    """
    results = collection.query(query_texts=[query], n_results=2)
    if results and results['documents'] and len(results['documents'][0]) > 0:
        return " | ".join(results['documents'][0])
    return "No matching records found in local CO2 emissions database."