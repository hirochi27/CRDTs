import threading
from typing import List, Self, Optional
import json


class AddOnlySet:
    setcrdt= {}
    setcrdt_sub = {}
    lock: threading.Lock


    def __init__(self, processes: int):
        self.setcrdt= set()
        self.setcrdt_sub = set()
        self.lock = threading.Lock()

    def add(self, value: int):
        self.lock.acquire()
        self.setcrdt.add(value)
        self.lock.release()

    def sub(self, value: int):
        self.lock.acquire()
        self.setcrdt_sub.add(-value)
        self.lock.release()

    def value(self) -> int:
        return self.setcrdt - self.setcrdt_sub

    def merge_add(self, another_state: Self):
        self.lock.acquire()
        self.setcrdt= self.setcrdt| another_state.setcrdt
        # for i in range(len(self.set)):
        #     for k in range(value):
        #     if self.set[i] and 
        # for i in range(len(self.counter)):
        #     self.counter[i] = max(self.counter[i], another_state.counter[i])
        self.lock.release()

    def merge_sub(self, another_state: Self):
        self.lock.acquire()
        self.setcrdt= self.setcrdt| another_state.setcrdt
        self.lock.release()




    def serialize(self) -> bytes:
        data_list = {"add": list(self.setcrdt), "sub" : list(self.setcrdt_sub)}
        return bytes(json.dumps(data_list), 'utf-8')


    @staticmethod
    def deserialize(s: bytes) -> Optional['AddOnlySet']:
        #counter: List[int]
        try:
            deserialized_json = json.loads(s)
            # if isinstance(deserialized_json, dict) and all(isinstance(item, list) for item in deserialized_json.values()):
            add_set = set(deserialized_json["add"])
            sub_set = set(deserialized_json["sub"])  
            #     # counter_sub = deserialized_json["counter_sub"]
            # else:
            #     return None
        except json.JSONDecodeError:
            return None

        result = AddOnlySet(3)
        result.setcrdt= set(add_set)
        result.setcrdt_sub = set (sub_set)
        return result

class AddOnlyOpSet:
    setcrdt= {}
    # setcrdt_sub = {}
    setcrdt_number = {}
    lock: threading.Lock
    

    def __init__(self):
        self.setcrdt = set()
        self.setcrdt_number = {}
        self.lock = threading.Lock()


    def add(self, value: int):
        self.lock.acquire()
        if value in self.setcrdt_number:
            self.setcrdt_number[value] += 1
        else:
            self.setcrdt_number[value] = 1
        # self.setcrdt.add(value)
        self.lock.release()
   
    def sub(self, value: int):
        self.lock.acquire()
        if value in self.setcrdt_number:
            self.setcrdt_number[value] -= 1
        else:
            self.setcrdt_number[-value] = 0
        # self.setcrdt.remove(-value)
        self.lock.release()

    def value(self) -> int:
        return self.setcrdt