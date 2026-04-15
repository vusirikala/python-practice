import threading

import time

def worker():
    counter = 0
    while True:
        time.sleep(1)
        counter += 1
        print(counter)

# As soon as the main thread and the other important threads have finished, we can just quit. 
# Because this is just a deamon thread.
# If any other thread is running, the deamon thread will continue to run.
t = threading.Thread(target = worker, daemon = True)
t.start()

input ("press enter to quit")
