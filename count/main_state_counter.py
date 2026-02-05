import threading
import socket
import sys
from typing import List

from crdts import AddOnlyStateCounter
counter = AddOnlyStateCounter(3)


def receiver(sock: socket.socket):
    global counter
    while True:
        recv_bytes = sock.recv(1024)
        state = AddOnlyStateCounter.deserialize(recv_bytes)
        print(state)
        if state == None:
            continue
        counter.merge(state)
        print(f"受信後の値: {counter.value()}")




def client(process_id: int, sock: socket.socket, another_ports: List[int]):
    global counter
    while True:
        try:
            value = int(input("計算したい値を入力: "))
            if value >= 0:
                counter.add(process_id, value)
                print(f"現在の値: {counter.value()}")
            elif value < 0:
                counter.sub(process_id, value)
                print(f"現在の値: {counter.value()}")
        except TypeError:
            print("数字以外が入力されました")
            continue

        for p in another_ports:
            sock.sendto(counter.serialize(), ("127.0.0.1", p))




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

    client(port-8000, sock, another_ports)

    t.join()
