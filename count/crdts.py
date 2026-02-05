import threading
from typing import List, Self, Optional
import json


class AddOnlyStateCounter:
    counter: List[int]
    counter_sub: List[int] 
    lock: threading.Lock


    def __init__(self, processes: int):
        self.counter = [0 for _ in range(processes)]
        self.counter_sub = [0 for _ in range(processes)]
        self.lock = threading.Lock()


    def add(self, process_id: int, value: int):
        if len(self.counter) <= process_id:
            return

        self.lock.acquire()
        self.counter[process_id] += value
        self.lock.release()

    def sub(self, process_id: int, value: int):
        self.lock.acquire()
        self.counter_sub[process_id] += value
        self.lock.release()


    def value(self) -> int:
        result = 0
        for c in self.counter:
            result += c
        for k in self.counter_sub:
            result += k
        return result 


    def merge(self, another_state: Self):
        self.lock.acquire()
        for i in range(len(self.counter)):
            self.counter[i] = max(self.counter[i], another_state.counter[i])
        self.lock.release()

        self.lock.acquire()
        for i in range(len(self.counter_sub)):
            self.counter_sub[i] = min(self.counter_sub[i], another_state.counter_sub[i])
        self.lock.release()



    def serialize(self) -> bytes:
        data = {"counter": self.counter, "counter_sub":self.counter_sub}
        return bytes(json.dumps(data), 'utf-8')


    @staticmethod
    def deserialize(s: bytes) -> Optional['AddOnlyStateCounter']:
        counter: List[int]
        counter_sub: List[int]
        try:
            deserialized_json = json.loads(s)
            if isinstance(deserialized_json, dict) and all(isinstance(item, list) for item in deserialized_json.values()):
                counter = deserialized_json["counter"]
                counter_sub = deserialized_json["counter_sub"]
            else:
                return None
        except json.JSONDecodeError:
            return None

        result = AddOnlyStateCounter(len(counter))
        result.counter = counter
        result.counter_sub = counter_sub
        return result



class AddOnlyOpCounter:
    counter: int
    lock: threading.Lock


    def __init__(self):
        self.counter = 0
        self.lock = threading.Lock()


    def add(self, value: int):
        self.lock.acquire()
        self.counter += value
        self.lock.release()
   
    def value(self) -> int:
        return self.counter