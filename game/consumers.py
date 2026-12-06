import json
import random

from channels.generic.websocket import WebsocketConsumer

from .engine import Tetris

# Les salles ouvertes : nom de la salle -> {"seed": ..., "games": {1: partie du joueur 1, 2: partie du joueur 2}}
rooms = {}


class DuelConsumer(WebsocketConsumer):

    # Un joueur arrive sur la page duel
    def connect(self):
        self.room_name = self.scope["url_route"]["kwargs"]["room"]
        self.room = None

        # Premier joueur : on crée la salle
        # La seed est la même pour les deux joueurs, donc ils ont les mêmes pièces
        if self.room_name not in rooms:
            rooms[self.room_name] = {"seed": random.randint(0, 1000000), "games": {}}

        room = rooms[self.room_name]

        # Salle pleine : on refuse la connexion
        if len(room["games"]) == 2:
            self.close()
            return

        self.room = room
        self.player = len(room["games"]) + 1  # 1 ou 2
        room["games"][self.player] = Tetris(room["seed"])
        self.accept()

    # Un joueur quitte la page : on supprime la salle
    def disconnect(self, close_code):
        if self.room is not None and rooms.get(self.room_name) is self.room:
            del rooms[self.room_name]

    # Un joueur envoie une touche, ou "tick" pour faire avancer sa partie
    def receive(self, text_data):
        # La salle a été supprimée : l'adversaire est parti
        if rooms.get(self.room_name) is not self.room:
            self.send(json.dumps({"status": "left"}))
            return

        # Il manque encore un joueur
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
            self.send(json.dumps({"status": "playing", "me": game.toDict(), "opponent": opponent.toDict()}))