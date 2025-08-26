import os
from celery import Celery
from dotenv import load_dotenv
from app.game_logic import graphql_request

load_dotenv()

celery = Celery("tasks", broker=os.getenv("CELERY_BROKER_URL"))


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
