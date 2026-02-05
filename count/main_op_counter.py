import threading
import socket
import sys
from typing import List

from crdts import AddOnlyOpCounter
counter = AddOnlyOpCounter()


def receiver(sock: socket.socket):
    global counter
    while True:
        recv_bytes = sock.recv(8)
        op = int.from_bytes(recv_bytes, byteorder="big", signed=True)  # u64
        counter.add(op)
        print(f"受信後の値: {counter.value()}")



def client(sock: socket.socket, another_ports: List[int]):
    global counter
    while True:
        add_value: int
        try:
            add_value = int(input("加算したい値を入力: "))
        except TypeError:
            print("数字以外が入力されました")
            continue

        counter.add(add_value)
        print(f"現在の値: {counter.value()}")


        op_bytes = add_value.to_bytes(8, byteorder="big", signed=True)  # u64
        for p in another_ports:
            sock.sendto(op_bytes, ("127.0.0.1", p))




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
