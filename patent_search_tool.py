from embedding import get_embedding
from opensearch_client import get_opensearch_client

#--------------------------------------------------------------------------------------
#                                  Keyword Search Block
#--------------------------------------------------------------------------------------

def keyword_search(query_text , top_k=20):
    """
        Perform keyword search using opensearch
        Args:
            query_text(str) : User Question
            tok_k(int) : How many top result you want

        Returns:
            list of searched results 
    """

    client = get_opensearch_client("localhost" , 9200)
    index_name = "patents"

    try:
        # Create a keyword Search Query
        search_query = {
            "size" : top_k,
            "query" : {"match" : {"abstract" : query_text}},
            "_source": ["title", "abstract", "publication_date", "patent_id"]
        }

        response = client.search(index=index_name , body=search_query)
        return response['hits']['hits']
    except Exception as e:
        print(f"Keyword search Error : " , str(e))
        return []
    

#--------------------------------------------------------------------------------------
#                                   Semantic Search Block
#--------------------------------------------------------------------------------------

def semantic_search(query , top_k = 20):
    """
        Perform semantic search using vector embeddings
        Args:
            query_text(str) : User Question
            tok_k(int) : How many top result you want

        Returns:
            list of searched results 
    """

    client = get_opensearch_client("localhost" , 9200)
    index_name = "patents"

    try:
        # Get embedding of the query
        query_embedding = get_embedding(query)

        # Create a semantic search query
        search_query = {
            "size" : top_k,
            "query" : {
                "knn" : {
                    "embedding" : {
                        "vector" : query_embedding,
                        "k" : top_k
                    }
                }
            },
            "_source" : ["title" , "abstract","publication_date","patent_id"]
        }

        response = client.search(index=index_name , body=search_query)
        return response['hits']['hits']
    
    except Exception as e:
        print("Error in Semantic search : " , str(e))
        return []



#--------------------------------------------------------------------------------------
#                                   Hybrid Search Block
#--------------------------------------------------------------------------------------

def hybrid_search(query : str , top_k = 20):
    """
        Perform semantic search using vector embeddings
        Args:
            query_text(str) : User Question
            tok_k(int) : How many top result you want

        Returns:
            list of searched results 
    """

    client = get_opensearch_client("localhost" , 9200)
    index_name = "patents"

    try:
        # Get embedding of the query
        query_embedding = get_embedding(query)

        # Create a hybrid search query
        search_query = {
            "size" : top_k,
            "query" : {
                "bool" : {
                    "should" : [
                        {"knn" : {"embedding" : {"vector" : query_embedding , "k" : top_k}}},
                        {"match" : {"abstract" : query}}
                    ]
                }
            },
            "_source" : ["title" , "abstract","publication_date","patent_id"]
        }

        response = client.search(index=index_name , body=search_query)
        return response['hits']['hits']
    except Exception as e:
        print("Hybrid Search Fail : " , str(e))
        
        # Fall back to keyword search
        try:
            fallback_query = {
                "size" : top_k,
                "query" : {"match" : {"abstract" : query}},
                "_source" : ["title" , "abstract","publication_date","patent_id"]
            }
            response = client.search(index = index_name , body=fallback_query)
            return response['hits']['hits']
        except Exception as e2:
            print(f"fallback search error : " , str(e2))
            return []
        




if __name__ == "__main__":
    query = "lithium battery"

    # keyword_results = keyword_search(query , top_k=2)
    # for res in keyword_results:
    #     print(res)
    #     print("*"*80)

    # semantic_result = semantic_search(query , 2)
    # for res in semantic_result:
    #     print(res)
    #     print("*"*80)

    hybrid_result = hybrid_search(query , 2)
    for res in hybrid_result:
        print(res)
        print("*"*80)