conversations = {}

def get_state(user_id: str):

    if user_id not in conversations:

        conversations[user_id] = {
            "step": "start",
            "data": {}
        }

    return conversations[user_id]


def reset_state(user_id: str):

    conversations[user_id] = {
        "step": "start",
        "data": {}
    }