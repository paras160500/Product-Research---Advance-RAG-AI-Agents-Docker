import requests

def get_serpapi_url(data , api_key):
    """
        Construct the serp api URL from the provided data
        Args:
            data(dict) : The data containing the serpapi url
        Returns:
            Complete serpapi url with the serpapi key as well
    """
    
    # Get the url from the data 
    serpapi_url = data['serpapi_link']

    # Add Api key to URL if its not present
    if "api_key=" not in serpapi_url:
        seperator = "&" if "?" in serpapi_url else "?"
        serpapi_url = f"{serpapi_url}{seperator}api_key={api_key}"

    return serpapi_url

def get_data_from_serpapi(serpapi_url , api_key):
    """
        Fetch data from the given serpapi_url 
        Args:
            serpapi_url(str) : the url which we want to get data from
        Returns:
            Parsed JSON Response
        Raise:
            HTTPERROR :- If code return with HTTP Error 
    """

    # pass the api key as parameter 
    params = {'api_key' : api_key}
    response = requests.get(serpapi_url , params=params)

    if response.status_code == 200:
        return response.json()
    else:
        response.raise_for_status()