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

def find_foods(sight):
    food_coordinates = []
    # x -> sight keys
    for x in sight:
        # y -> sight values
        for y in sight[x]:
            # Check if is food
            if  sight[x][y] == 2 or sight[x][y] == 3:
                food_coordinates.append((int(x), int(y)))
            #else:
                #print("nothing\n")
    return food_coordinates


def avoid_obstacles(state, head):

    pass

def calculate_distance(head_x, head_y, food):
    food_x, food_y = food[:2]
    return abs(head_x - food_x) + abs(head_y - food_y) 

def no_selfkill(head, item):

    pass

def decide_move(snake_head, food, snake_body):
    
    # head = [x,y]
    x, y = snake_head

    possible_moves = {
        "d": (x + 1, y),  # Direita
        "a": (x - 1, y),  # Esquerda
        "s": (x, y + 1),  # Baixo
        "w": (x, y - 1)   # Cima
    }

    safe_moves = []
    for direction, next_pos in possible_moves.items():
        print("next_pos: " + str(next_pos))
        if next_pos not in map(tuple, snake_body):
            safe_moves.append(direction)
            print("choosed: " + str(next_pos))

    # Se não houver movimentos seguros, retorna um movimento padrão
    if not safe_moves:
        return "d"

    # Escolhe o movimento seguro mais próximo da comida
    best_move = min(safe_moves, key=lambda move: calculate_distance(possible_moves[move][0], possible_moves[move][1], food[:2]))
    print(best_move)

    return best_move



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
                sight = state.get("sight", {})
                print("body:  " + str(body))
                print("\n")

                if body:
                    snake_head = body[0]
                    print("snake_head:  " + str(snake_head))
                    print("\n")

                # lista de coordenadas de comida (food and super food)
                foods = find_foods(sight)
                print("foods: " + str(foods))
                print("\n")


                if foods:
                    food = foods[0]
                    print("food:  " + str(food))
                    # Decide o movimento baseado na posição da comida
                    key = decide_move(snake_head, food, body)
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