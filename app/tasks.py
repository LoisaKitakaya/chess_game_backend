import os
import requests
from celery import Celery
from dotenv import load_dotenv
from app.security import get_user_session

load_dotenv()

ARIADNE_URL = os.getenv("ARIADNE_URL")

celery = Celery("tasks", broker=os.getenv("CELERY_BROKER_URL"))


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
            player1 { id username }
            player2 { id username }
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


def get_users_active_games(user_id):
    query = """
    query($userId: ID!) {
        usersActiveGames(user_id: $userId) {
            id
            player1 { id username }
            player2 { id username }
            isAi
            variant
            status
        }
    }
    """
    variables = {"userId": user_id}

    result = graphql_request(query, variables)

    if "errors" in result:
        raise ValueError(result["errors"][0]["message"])

    return result["data"]["usersActiveGames"]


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


@celery.task
def forfeit_game(game, user_id):
    import time

    time.sleep(30)  # Wait 30s for reconnect

    if not get_user_session(user_id):
        if game["status"] == "active":
            status = "forfeited"

            result = "1-0" if game["player2_id"] == user_id else "0-1"

            end_game(game["id"], status, result)


@celery.task
def save_chat_message(game_id, user_id, message):
    mutation = """
    mutation($gameId: ID!, $userId: ID!, $message: String!) {
        createChatMessage(game_id: $gameId, user_id: $userId, message: $message) {
            success
            message
            id
        }
    }
    """
    variables = {"gameId": game_id, "userId": user_id, "message": message}

    graphql_request(mutation, variables)
