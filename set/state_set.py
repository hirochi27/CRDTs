import threading
import socket
import sys
from typing import List

from crdts import AddOnlySet
setcrdt = AddOnlySet(3)


def receiver(sock: socket.socket):
    global setcrdt
    while True:
        recv_bytes = sock.recv(1024)
        state = AddOnlySet.deserialize(recv_bytes)
        print(state)
        if state == None:
            continue
        setcrdt.merge_add(state)
        setcrdt.merge_sub(state)
        print(f"受信後の値: {setcrdt.value()}")




def client(sock: socket.socket, another_ports: List[int]):
    global setcrdt
    value = []
    while True:
        # try:
        value = list(map(int, input("追加したいsetを入力: ").split()))
        print(value)
        try:
            for i in value:
                if i < 0:
                    setcrdt.sub(i)
                elif i >= 0:
                    setcrdt.add(i)
                print(setcrdt)
        except TypeError:
            print("数字以外が入力されました")
            continue

        for p in another_ports:
            sock.sendto(setcrdt.serialize(), ("127.0.0.1", p))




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


