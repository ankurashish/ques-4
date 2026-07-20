import threading

class SharedCounter:
    def __init__(self):
        self.value = 0

def run_unsynchronized_demo():
    counter = SharedCounter()
    NUM_LOOPS = 500
    # Two-party synchronization point to force a deterministic race condition collision
    barrier = threading.Barrier(2)

    def worker():
        for _ in range(NUM_LOOPS):
            # Step 1: Read shared variable
            local_val = counter.value
            
            # Synchronize threads right after reading so they hold the exact same stale value
            try:
                barrier.wait()
            except threading.BrokenBarrierError:
                pass
                
            # Step 2: Modify and write back
            counter.value = local_val + 1

    t1 = threading.Thread(target=worker)
    t2 = threading.Thread(target=worker)
    t1.start()
    t2.start()
    t1.join()
    t2.join()

    print(f"--- Unsynchronized Run Result ---")
    print(f"Expected Final Count: {NUM_LOOPS * 2}")
    print(f"Actual Final Count:   {counter.value}")
    print(f"Status: Deterministically Incorrect (Collision Confirmed)\n")

def run_synchronized_demo():
    counter = SharedCounter()
    NUM_LOOPS = 100000 # Scaling up loop iteration count to show production safety
    semaphore = threading.Semaphore(1) # Binary semaphore lock

    def worker():
        for _ in range(NUM_LOOPS):
            semaphore.acquire() # Entry Section (Wait)
            
            # Critical Section (Atomic read-modify-write)
            local_val = counter.value
            counter.value = local_val + 1
            
            semaphore.release() # Exit Section (Signal)

    t1 = threading.Thread(target=worker)
    t2 = threading.Thread(target=worker)
    t1.start()
    t2.start()
    t1.join()
    t2.join()

    print(f"--- Synchronized Run Result (Semaphore Fix) ---")
    print(f"Expected Final Count: {NUM_LOOPS * 2}")
    print(f"Actual Final Count:   {counter.value}")
    print(f"Status: Deterministically Correct\n")

if __name__ == "__main__":
    run_unsynchronized_demo()
    run_synchronized_demo()