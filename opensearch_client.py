from opensearchpy import OpenSearch
from embedding import get_embedding

def get_opensearch_client(host , port):
    """
        Get cleint of the opensearch
        Args:
            host: The host we want to give 
            port : Port number 
        Returns:
            Returns the client object
    """
    client = OpenSearch(
        hosts=[{'host' : host , "port" : port}],
        http_compress = True,
        timeout = 30,
        max_retries = 3,
        retry_on_timeout = True
    )

    if client.ping():
        print("Connected to opensearch")
        info = client.info()
        print(f"Cluster name : {info['cluster_name']}")
        print(f"Opensearch version : {info['version']['number']}")
    else:
        print("Connection Failed")
        raise ConnectionError("failed to connect to Opensearch")
    
    return client

def create_index_if_not_exists(client:OpenSearch , index_name):
    """
        Create an opensearch index with proper maping for vector search if its not there
        Args:
            client: Opensearch client instance
            index_name : str : Name of the index to create
    """

    # Delete the index if its already there
    if client.indices.exists(index=index_name):
        print(f"Deleting the old index to recreate a new one")
        client.indices.delete(index=index_name)
        
    sample_embedding = "This is the sample text"
    dimensions = len(get_embedding(sample_embedding)) # e.g., 768
    print(f"Using embedding dimensions: {dimensions}")

    # Define the blueprint
    mappings = {
        "mappings": {
            "properties": {
                "title": {"type": "text"},
                "abstract": {"type": "text"},
                "publication_date": {
                    "type": "date",
                    "format": "yyyy-MM-dd||yyyy||epoch_millis||strict_date_optional_time",
                },
                "patent_id": {"type": "keyword"},
                "pdf": {"type": "keyword"},
                "token_count": {"type": "integer"},
                "embedding": {"type": "knn_vector", "dimension": dimensions},
            }
        },
        "settings": {
            "index": {
                "knn": True,
                "knn.space_type": "cosinesimil",  # Use cosine similarity for embeddings
            }
        },
    }

    # 4. Always create the index
    try:
        client.indices.create(index=index_name, body=mappings)
        print(f"Created index '{index_name}' successfully.")
    except Exception as e:
        print(f"Error creating index: {e}")
        raise