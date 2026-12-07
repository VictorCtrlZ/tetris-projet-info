import json
import random

from channels.generic.websocket import WebsocketConsumer

from .engine import Tetris

# Opened rooms : room name -> {"seed": ..., "games": {1: player 1 game, 2: player 2 game}}
rooms = {}


class DuelConsumer(WebsocketConsumer):

    # A player goes to the "duel" page
    def connect(self):
        self.room_name = self.scope["url_route"]["kwargs"]["room"]
        self.room = None

        # First player, the room is created. The seed is the same for both players so they have the same pieces
        if self.room_name not in rooms:
            rooms[self.room_name] = {"seed": random.randint(0, 1000000), "games": {}}

        room = rooms[self.room_name]

        if len(room["games"]) == 2:
            self.close()
            return

        self.room = room
        self.player = len(room["games"]) + 1  # 1 ou 2
        room["games"][self.player] = Tetris(room["seed"])
        self.accept()

    def disconnect(self, close_code):
        if self.room is not None and rooms.get(self.room_name) is self.room:
            del rooms[self.room_name]

    def receive(self, text_data):
        if rooms.get(self.room_name) is not self.room:
            self.send(json.dumps({"status": "left"}))
            return

        if len(self.room["games"]) < 2:
            self.send(json.dumps({"status": "waiting"}))
            return

        game = self.room["games"][self.player]
        if self.player == 1:
            opponent = self.room["games"][2]
        else:
            opponent = self.room["games"][1]

        if text_data == "left":
            game.left()
        elif text_data == "right":
            game.right()
        elif text_data == "rotate":
            game.rotation()
        elif text_data == "fastOn":
            game.setFastFall(True)
        elif text_data == "fastOff":
            game.setFastFall(False)
        elif text_data == "tick":
            game.tick(50)
            self.send(
                json.dumps(
                    {
                        "status": "playing",
                        "me": game.toDict(),
                        "opponent": opponent.toDict(),
                    }
                )
            )
