import threading
import socket
import sys
import json
from typing import List

from crdts import AddOnlyOpGraph
graph = AddOnlyOpGraph()

def receiver(sock: socket.socket):
    global graph
    while True:
        recv_bytes = sock.recv(1024)
        data = json.loads(recv_bytes)
        if data["op"] == "top":
            graph.top_add(data["value"])
        elif data["op"] == "side":
            graph.side_add((data["value1"], data["value2"]))

        elif data["op"] == "-top":
            graph.top_sub(data["value"])
        elif data["op"] == "-side":
            graph.side_sub((data["value1"], data["value2"]))

        print(f"受信後の頂点: {graph.value_e()}")
        print(f"受信後の辺: {graph.value_s()}")
     # TODO: sub top/side

def client(sock: socket.socket, another_ports: List[int]):
    global graph
    while True:
        try:
            add_value = input("追加したい頂点or辺を入力: ").split()
            if add_value[0] == "top":
                value_e = add_value[1]
                graph.top_add(value_e)
                data = {"op" : add_value[0], "value" : add_value[1]}

            elif add_value[0] == "side": 
                value_s = tuple(add_value[1:3])
                graph.side_add(value_s)
                data = {"op" : add_value[0], "value1" : add_value[1], "value2" : add_value[2]}
            
            elif add_value[0] == "-top":
                value_e = add_value[1]
                graph.top_sub(value_e)
                data = {"op" : add_value[0], "value" : add_value[1]}

            elif add_value[0] == "-side":
                value_s = tuple(add_value[1:3])
                graph.side_sub(value_s)
                data = {"op" : add_value[0], "value1" : add_value[1], "value2" : add_value[2]}


            for p in another_ports:
                sock.sendto(json.dumps(data).encode(),  ("127.0.0.1", p))
            # if data["op"] == "add":
            #     pass
        except TypeError:
            print("数字以外が入力されました")

        print(f"現在の頂点: {graph.value_e()}")
        print(f"現在の辺: {graph.value_s()}")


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
