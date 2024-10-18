"""Example client."""
import asyncio
import getpass
import json
import os

# Next 4 lines are not needed for AI agents, please remove them from your code!
import pygame
import websockets

pygame.init()
program_icon = pygame.image.load("data/icon2.png")
pygame.display.set_icon(program_icon)


def avoid_obstacles(state, head):

    pass

def calculate_distance(head, item):
    
    pass

def no_selfkill(head, item):

    pass

def decide_move(snake_head, food):
    
    # head = [x,y]
    x, y = snake_head
    food_x, food_y = food[:2]

    if x < food_x:
        return "d"  # Move right
    elif x > food_x:
        return "a"  # Move left
    elif y < food_y:
        return "s"  # Move down
    elif y > food_y:
        return "w"  # Move up
    else:
        return "d"  # default



async def agent_loop(server_address="localhost:8000", agent_name="student"):
    """Example client loop."""
    async with websockets.connect(f"ws://{server_address}/player") as websocket:
        # Receive information about static game properties
        await websocket.send(json.dumps({"cmd": "join", "name": agent_name}))

        # Next 3 lines are not needed for AI agent
        SCREEN = pygame.display.set_mode((299, 123))
        SPRITES = pygame.image.load("data/pad.png").convert_alpha()
        SCREEN.blit(SPRITES, (0, 0))

        while True:
            try:
                state = json.loads(
                    await websocket.recv()
                )  # receive game update, this must be called timely or your game will get out of sync with the server
                print(
                    state
                )  # print the state, you can use this to further process the game state
                # Next lines are only for the Human Agent, the key values are nonetheless the correct ones!

                body = state.get("body", [])
                foods = state.get("food", [])

                if body:
                    snake_head = body[0]

                if foods:
                    food = foods[0]
                    # Decide o movimento baseado na posição da comida
                    key = decide_move(snake_head, food)
                else:
                    # Se não houver comida, continue se movendo para a direita
                    key = "d"


                await websocket.send(
                    json.dumps({"cmd": "key", "key": key})
                )  # send key command to server - you must implement this send in the AI agent

            except websockets.exceptions.ConnectionClosedOK:
                print("Server has cleanly disconnected us")
                return


# DO NOT CHANGE THE LINES BELLOW
# You can change the default values using the command line, example:
# $ NAME='arrumador' python3 client.py
loop = asyncio.get_event_loop()
SERVER = os.environ.get("SERVER", "localhost")
PORT = os.environ.get("PORT", "8000")
NAME = os.environ.get("NAME", getpass.getuser())
loop.run_until_complete(agent_loop(f"{SERVER}:{PORT}", NAME))
