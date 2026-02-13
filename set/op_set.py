import threading
import socket
import sys
import json
from typing import List

from crdts import AddOnlyOpSet
setcrdt = AddOnlyOpSet()

def receiver(sock: socket.socket):
    global setcrdt
    while True:
        recv_bytes = sock.recv(1024)
        data = json.loads(recv_bytes)
        if data["op"] == "add":
            setcrdt.add(data["value"])
        elif data["op"] == "sub":
            setcrdt.sub(data["value"])
        print(f"受信後の値: {setcrdt.value()}")
        

def client(sock: socket.socket, another_ports: List[int]):
    global setcrdt
    while True:
        add_value: int
        try:
            add_value = list(map(int, input("追加したいsetを入力: ").split()))
            for i in add_value:
                if i >= 0:
                    value = i
                    setcrdt.add(value)
                    data = {"op" : "add", "value" : value}
                elif i < 0:
                    value = i
                    setcrdt.sub(value)
                    data = {"op":"sub", "value": value} 
                print("add" + str(add_value))   

                for p in another_ports:
                    sock.sendto(json.dumps(data).encode(),  ("127.0.0.1", p))
        except TypeError:
            print("数字以外が入力されました")

        count = [k for k, v in setcrdt.setcrdt_number.items() if v > 0]

        print(f"現在の値: {count}")

 


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python main.py [port]", file=sys.stderr)
        exit(1)


    port = int(sys.argv[1])
    another_ports = [x for x in [8000, 8001, 8002] if x != port]
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("127.0.0.1", port))

    t = threading.Thread(target=receiver, args=(sock,))
    t.start()

    client(sock, another_ports)

    t.join()