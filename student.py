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
            #print("sight[x][y]" + str(sight[x][y]))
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

# esta bosta faz self kill !!!
# ahhhhhhhhhhhhhhhhhhh
# ahahahhahah
def decide_move2(snake_head, range, map_size, current_direction, snake_body):
    x, y = snake_head
    border_distance = range           # Distância para ver a borda
    vertical_step = range * 2 + 1   # Passos para baixo para explorar novas áreas

    if current_direction in ["a", "d"]:
        # Se está a menos de 'vertical_step' da borda, ajuste o passo para o máximo possível
        max_vertical_step = min(vertical_step, map_size[1] - y - 1 if current_direction == "s" else y)
        if max_vertical_step < 3:  # Se for muito pequeno, talvez não valha a pena [we hope so ;) ]
            max_vertical_step = 0
    else:
        max_vertical_step = vertical_step

    possible_moves = {
        "d": (x + border_distance, y),  # Direita
        "a": (x - border_distance, y),  # Esquerda
        "s": (x, y + max_vertical_step),  # Baixo
        "w": (x, y - max_vertical_step)   # Cima
    }
    
    # se for ["a", "d"]
    # senao continua (na mesma direção)
    if current_direction in ["a", "d"]:
        # se e conseguir ver a borda (0 ou map_size[0])
        if (x - range == 0 and current_direction == "a") or (x + range == map_size[0] and current_direction == "d"):
            # ve se pode ir para baixo, senao vai para cima
            next_move = "s" if y + vertical_step < map_size[1] else "w"
            # ver distancia ate borda > range, mas menor que range * 2 +1
            # se for temos que ir ver a mesma, para nao deixar caminhos por ver
            #if y + vertical_step < map_size[1]:
            #    next_move = "s"
            #elif y + range  < map_size[1]:
            #    next_move = "s"
            #elif y - range  > map_size[1]:
            #    next_move = "w"
            #else:
            #    "w"
        else:
            next_move = current_direction
    else:
        if (y + range == map_size[1] and current_direction == "s") or (y - range < 0 and current_direction == "w"):
            # Muda para um movimento horizontal
            next_move = "d" if x + border_distance < map_size[0] else "a"
        else:
            next_move = current_direction

    # NAO CONFIO NISTO, TENHO Q FAZER DO NEXT_POS UMA LISTA E TER VARIAS OPÇOES POSSIVEIS...MAYBE
    # obtem a proxiam posiçao conforme o mov. escolhido
    next_pos = possible_moves[next_move]
    print("next_pos" + str(next_pos))
    # ve se esta no corpo da cobra
    if next_pos in map(tuple, snake_body):
        # lista de safe moves (nao estao no corpo da cobra)
        safe_moves = [direction for direction, pos in possible_moves.items() if pos not in map(tuple, snake_body)]
        print("safe_moves: " + str(safe_moves))
        if safe_moves:
            # Priorizar movimentos próximos da direção original
            if current_direction in safe_moves:
                next_move = current_direction
            else:
                next_move = safe_moves[0]  # Escolhe o primeiro movimento seguro
        else:
            # Se não houver movimentos seguros, retorne um movimento padrão
            next_move = "d"

    return next_move
        
    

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
                snake = state.get("snakes", {})
                body = state.get("body", [])
                sight = state.get("sight", {})
                #print("sight:  " + str(sight))
                #print("\n")
                size = state.get("size", [])
                range = state.get("range")
                print("range:  " + str(range))
                print("\n")
                print("body:  " + str(body))
                print("\n")

                if size:
                    map_size = size
                    print("map_size: " + str(map_size))

                if body:
                    snake_head = body[0]
                    print("snake_head:  " + str(snake_head))
                    print("\n")

                # lista de coordenadas de comida (food and super food)
                foods = find_foods(sight)
                print("foods: " + str(foods))
                print("\n")


                if foods and body:
                    food = foods[0]
                    print("food:  " + str(food))
                    # Decide o movimento baseado na posição da comida
                    key = decide_move(snake_head, food, body)
                elif body:
                    current_direction = "d"
                    key = decide_move2(snake_head, range, map_size, current_direction, body)
                    #print("map_size: " + str(map_size))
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