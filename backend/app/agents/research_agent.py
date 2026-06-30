import os
from tavily import TavilyClient

client = TavilyClient(
    api_key= os.getenv("TAVILY_API_KEY")
)

def research_job(title : str):

    query= f""" {title} job description,
    required skills, responsibilities, requirements, salary range in India """

    result= client.search(
        query= query,
        search_depth= "advanced",
        max_results= 5
    )

    return result