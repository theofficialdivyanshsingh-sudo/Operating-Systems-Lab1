"""Part C: threads and IPC (pipe, multiprocessing Queue, Lock)."""
import os, threading, multiprocessing as mp

def pipe_demo():
    r, w = os.pipe()
    pid = os.fork()
    if pid == 0:                      # child = writer
        os.close(r)
        os.write(w, b"Hello from child via pipe")
        os.close(w); os._exit(0)
    os.close(w)                       # parent = reader
    print("[pipe] parent received:", os.read(r, 1024).decode())
    os.close(r); os.waitpid(pid, 0)

def producer(q, n):
    for i in range(n): q.put(i * i)
    q.put(None)                       # sentinel

def queue_demo():
    q = mp.Queue()
    p = mp.Process(target=producer, args=(q, 5)); p.start()
    while (item := q.get()) is not None:
        print("[queue] consumer got", item)
    p.join()

def thread_demo():
    counter, lock = 0, threading.Lock()
    def work():
        nonlocal counter
        for _ in range(100000):
            with lock: counter += 1
    ts = [threading.Thread(target=work) for _ in range(4)]
    [t.start() for t in ts]; [t.join() for t in ts]
    print(f"[threads] counter={counter} (expected 400000)")

if __name__ == "__main__":
    try:
        pipe_demo(); queue_demo(); thread_demo()
    except OSError as e:
        print("IPC error:", e)
