import threading

import time

done = False

def worker(text):
    counter = 0
    while not done:
        time.sleep(1)
        counter += 1
        print(f"{text}: counter")

t = threading.Thread(target = worker, args=("ABC",))
t.start()

input ("press enter to quit")
done = True
