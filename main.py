import requests
import json
import sys
import websockets
import asyncio
import threading
import keyboard
import time

from websockets.asyncio.client import connect

url = input("Server URL (empty for https://dev.maelink.net/): ")
if url:
    pass
else:
    url = "https://dev.maelink.net/"

wsurl = f"wss://{url.removeprefix('https://')}socket"

def lineclear():
    sys.stdout.write('\x1b[1A\x1b[2K')  

def command(type, path, data, head):
    if type == "get":
        resp = requests.get(f"{url}/{path}", json=data, headers=head)
        return json.loads(resp.text)
    if type == "post":
        resp = requests.post(f"{url}/{path}", json=data, headers=head)
        return json.loads(resp.text)

def login(username,password):
    obj = {"username": f"{username}","password": f"{password}"}
    data = command("post","login",obj,None)
    if data["error"] == True:
        sys.exit("Stopping due to login error.")
    else:
        print(f"Welcome to Saltmarsh {(data["user"])["username"]}!")

    token = (data["user"])["token"]
    with open("token.txt", "w", encoding="utf-8") as file:
        file.write(token)

def register(username,password):
    obj = {"username": f"{username}","password": f"{password}"}
    command("post","register",obj,None)

async def listen_to_server():
    async with connect(wsurl) as websocket:
        while True:
            message = await websocket.recv()
            print(f"\nServer: {message}")

def websocket_thread():
    print("Connected to WS and thread running.")
    asyncio.run(listen_to_server())

def gethome(page):
    data = command("get",f"home?page={page}", None, None)
    for post in data["posts"]:
        print(f"{post['author']} - {post['content']}")

def posthome(token,content):
    data = {"content": content}
    command("post","home",data,{"Authorization": f"Bearer {token}"})

def main():
    print(f"Current server version is {command("get","version",None,None)["apiVersion"]}. If this is wrong something is wrong in the server.")

    todo = input("Register new account? Y/N: ")
    lineclear()

    u = input("Username: ")
    lineclear()
    p = input("Password: ")
    lineclear()

    if todo.lower() == "y":
        register(u,p)
        login(u,p)
    else:
        login(u,p)
    with open("token.txt", "r") as file:
        token = file.read()
    gethome(1)
    while True:
        while not keyboard.is_pressed("space"):
            time.sleep(0.01)

        while keyboard.is_pressed("space"):
            time.sleep(0.01)
        
        text = input("What do you want to say to home: ")
        posthome(token, text)
        lineclear()

threading.Thread(target=websocket_thread, daemon=True).start()
main()