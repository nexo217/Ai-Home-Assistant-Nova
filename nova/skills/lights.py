def handle_turn_on_light(params, session):
    room = params.get("room")

    return {
        "speech": f"Licht im {room} ist jetzt an.",
        "state_updates": {
            f"light_{room}": "on"
        }
    }


def handle_turn_off_light(params, session):
    room = params.get("room")
    session.state[f"light_{room}"] = "off"
    return {
        "speech": f"Licht im {room} ist jetzt aus.",
        "state_updates": {
            f"light_{room}": "off"
        }
    }
