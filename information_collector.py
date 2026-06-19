from dotenv import load_dotenv
import os
import requests, json
from pprint import pprint
from helper import get_data_from_serpapi , get_serpapi_url

load_dotenv()


def fetch_patent_data(query , dir_path):
    """ 
        Fetch patent data from SERPER Api and save it to the specified directory.

        Args:
            query(str) : Search query for patents.
            dir_path(str) : Directory to save the results
    """

    # Getting the API key ready
    SERPER_API_KEY = os.getenv("SERPER_API_KEY")
    if not SERPER_API_KEY:
        raise ValueError("Please provide a valid Serper API")
    
    # Ensure the output Directory Exists
    os.makedirs(dir_path , exist_ok=True)

    url = f"https://serpapi.com/search?engine=google_patents&q={query}&api_key={SERPER_API_KEY}"
    response = requests.get(url)
    
    if response.status_code != 200:
        print(f"Error fetching data : {response.status_code} , {response.text}")
        exit(1)
    
    if response.status_code == 200:
        data = response.json()
        for idx,patent in enumerate(data.get("organic_results" , [])):
            serper_url = get_serpapi_url(patent , api_key=SERPER_API_KEY)
            response_data = get_data_from_serpapi(serper_url , api_key=SERPER_API_KEY)
            if not response_data:
                print(f"Error fetching data from patent {idx} : No Data Returned")
                continue 

            with open(f"{dir_path}/patent_data_{idx}.json" , "w") as f:
                json.dump(response_data , f , indent=2)

            patent_citation = response_data.get("patent_citations",{}).get("original" , {})

            for idx2,citation in enumerate(patent_citation):
                serpapi_url2 = citation.get("serpapi_link" , None)
                if serpapi_url2:
                    citation_data = get_data_from_serpapi(serpapi_url2 , api_key=SERPER_API_KEY)
                    if citation_data:
                        with open(f"{dir_path}/citation_{idx}_{idx2}.json" , "w") as file:
                            json.dump(citation_data , file , indent=2)
                    else:
                        print(f"Error fetching data for citation {idx2} : No data returned")
                else:
                    print(f"No SerperAPI link found with the Citation {idx2}")

    else:
        print(f"Error :- {response.status_code} , {response.text}")


# if __name__ == "__main__":
#     query = input("Enter a Search Query for pattent : ")
#     dir_path = "results"
#     try:
#         fetch_patent_data(query,dir_path)
#         print(f"Patent Data fetched and saved to {dir_path}")
#     except Exception as e:
#         print(f"Error : {str(e)}")
