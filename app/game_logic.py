import os
import requests
from dotenv import load_dotenv

load_dotenv()

ARIADNE_URL = os.getenv("ARIADNE_URL")


def graphql_request(query, variables=None, token=None):
    headers = {"Content-Type": "application/json"}

    if token:
        headers["Authorization"] = f"Bearer {token}"

    data = {"query": query, "variables": variables}

    response = requests.post(ARIADNE_URL, headers=headers, json=data)

    return response.json()


def get_game(game_id):
    query = """
    query($gameId: ID!) {
        game(id: $gameId) {
            id
            player1 { id }
            player2 { id }
            isAi
            variant
            status
        }
    }
    """
    variables = {"gameId": game_id}

    result = graphql_request(query, variables)

    if "errors" in result:
        raise ValueError(result["errors"][0]["message"])

    return result["data"]["game"]


def end_game(game_id, status, result):
    mutation = """
    mutation($gameId: ID!, $status: String!, $result: String) {
        endGame(game_id: $gameId, status: $status, result: $result) {
            success
            message
            id
        }
    }
    """
    
    variables = {"gameId": game_id, "status": status, "result": result}
    
    result = graphql_request(mutation, variables)
    
    if "errors" in result:
        raise ValueError(result["errors"][0]["message"])
    
    return result["data"]["endGame"]
