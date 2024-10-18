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


def avoid_obstacles(self, state, head):

    pass

def calculate_distance(self, head, item):
    
    pass

def no_selfkill(self, head, item):

    pass

def decide_direction(self, head, item):
    
    # head = [x,y]
    x,y = head
    z,w = item
    if x < z :
        x += 1
    elif z < x:
        x -= 1
    elif y > w:
        y -= 1
    else : y += 1
    head = x,y
    return head


def decide_move(self, state):
    # ver moviemntos possiveis a partir da cabeça
    snake_head = state['snakes'][0]['body'][0]

    # visao limitada da cobra
    sight = state['snakes'][0]['sight']
    #lista de todas as frutas
    food = state['food']

    if not food:
        return "avoid_obstaculos(state, snake_head, sight)"

    # usar distância de Manhattan
    # closest_food = "calcular a fruta mais proxima"

    target_direction = decide_direction(self, snake_head, food[0])

    food[0].pop()

    # verificar se target_direction is sade

    return target_direction
    
    # "avoid_obstaculos(state, snake_head, sight)"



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

                key = decide_move(state)


                await websocket.send(
                    json.dumps({"cmd": "key", "key": key})
                )  # send key command to server - you must implement this send in the AI agent
                break
            except websockets.exceptions.ConnectionClosedOK:
                print("Server has cleanly disconnected us")
                return

            # Next line is not needed for AI agent
            pygame.display.flip()


# DO NOT CHANGE THE LINES BELLOW
# You can change the default values using the command line, example:
# $ NAME='arrumador' python3 client.py
loop = asyncio.get_event_loop()
SERVER = os.environ.get("SERVER", "localhost")
PORT = os.environ.get("PORT", "8000")
NAME = os.environ.get("NAME", getpass.getuser())
loop.run_until_complete(agent_loop(f"{SERVER}:{PORT}", NAME))
