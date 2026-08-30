import os
import requests

MONDAY_API_URL = "https://api.monday.com/v2"

def fetch_board_items(board_id: str, api_key: str):
    """
    Fetches all items and their column values from a monday.com board.
    Handles pagination automatically and uses updated GraphQL schema.
    """
    headers = {
        "Authorization": api_key,
        "Content-Type": "application/json"
    }
    
    query = """
    query ($boardId: [ID!], $cursor: String) {
      boards (ids: $boardId) {
        items_page (limit: 500, cursor: $cursor) {
          cursor
          items {
            id
            name
            column_values {
              id
              text
              value
              column {
                title
              }
            }
          }
        }
      }
    }
    """
    
    items = []
    cursor = None
    
    while True:
        variables = {"boardId": board_id, "cursor": cursor}
        response = requests.post(MONDAY_API_URL, json={"query": query, "variables": variables}, headers=headers)
        
        if response.status_code != 200:
            raise Exception(f"API Query failed with status code {response.status_code}: {response.text}")
            
        data = response.json()
        if "errors" in data:
            raise Exception(f"GraphQL Errors: {data['errors']}")
            
        board_data = data["data"]["boards"][0]["items_page"]
        raw_items = board_data["items"]
        
        for item in raw_items:
            row_dict = {"Item": item["name"], "id": item["id"]}
            for col in item["column_values"]:
                title = col.get("column", {}).get("title")
                if title:
                    row_dict[title] = col["text"]
            items.append(row_dict)
            
        cursor = board_data.get("cursor")
        if not cursor:
            break
            
    return items