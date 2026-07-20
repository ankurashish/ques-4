class Process:
    def __init__(self, pid, arrival_time, burst_time):
        self.pid = pid
        self.arrival_time = arrival_time
        self.burst_time = burst_time

def print_results(algo_name, processes, waiting_times, turnaround_times):
    print(f"=== {algo_name} Scheduling Results ===")
    print(f"PID\tArrival\tBurst\tWaiting\tTurnaround")
    total_wt = 0
    total_tat = 0
    for p in processes:
        wt = waiting_times[p.pid]
        tat = turnaround_times[p.pid]
        total_wt += wt
        total_tat += tat
        print(f"{p.pid}\t{p.arrival_time}\t{p.burst_time}\t{wt}\t{tat}")
    print(f"Average Waiting Time: {total_wt / len(processes):.2f}")
    print(f"Average Turnaround Time: {total_tat / len(processes):.2f}\n")

def simulate_fcfs(processes):
    # Sort by arrival time, maintain input order for ties
    sorted_proc = sorted(processes, key=lambda x: x.arrival_time)
    current_time = 0
    waiting_times = {}
    turnaround_times = {}
    
    for p in sorted_proc:
        if current_time < p.arrival_time:
            current_time = p.arrival_time
        waiting_times[p.pid] = current_time - p.arrival_time
        current_time += p.burst_time
        turnaround_times[p.pid] = waiting_times[p.pid] + p.burst_time
        
    print_results("First Come First Serve (FCFS)", processes, waiting_times, turnaround_times)

def simulate_sjf(processes):
    sorted_proc = sorted(processes, key=lambda x: x.arrival_time)
    waiting_times = {}
    turnaround_times = {}
    ready_queue = []
    current_time = 0
    i = 0
    completed = 0
    n = len(processes)
    
    while completed < n:
        while i < n and sorted_proc[i].arrival_time <= current_time:
            ready_queue.append(sorted_proc[i])
            i += 1
            
        if not ready_queue:
            current_time = sorted_proc[i].arrival_time
            continue
            
        # Tie-breaker: shortest burst first, then arrival time / process order
        ready_queue.sort(key=lambda x: (x.burst_time, x.arrival_time))
        p = ready_queue.pop(0)
        
        waiting_times[p.pid] = current_time - p.arrival_time
        current_time += p.burst_time
        turnaround_times[p.pid] = waiting_times[p.pid] + p.burst_time
        completed += 1
        
    print_results("Shortest Job First (SJF)", processes, waiting_times, turnaround_times)

def simulate_rr(processes, quantum):
    sorted_proc = sorted(processes, key=lambda x: x.arrival_time)
    waiting_times = {}
    turnaround_times = {}
    rem_burst = {p.pid: p.burst_time for p in processes}
    
    ready_queue = []
    current_time = 0
    i = 0
    n = len(processes)
    
    # Push initial arrivals
    while i < n and sorted_proc[i].arrival_time <= current_time:
        ready_queue.append(sorted_proc[i])
        i += 1
        
    while ready_queue:
        p = ready_queue.pop(0)
        
        exec_time = min(quantum, rem_burst[p.pid])
        current_time += exec_time
        rem_burst[p.pid] -= exec_time
        
        # Rule: Enqueue new arrivals that appeared *during* the quantum first
        while i < n and sorted_proc[i].arrival_time <= current_time:
            ready_queue.append(sorted_proc[i])
            i += 1
            
        # If the preempted job still needs time, append it back after new arrivals
        if rem_burst[p.pid] > 0:
            ready_queue.append(p)
        else:
            turnaround_times[p.pid] = current_time - p.arrival_time
            waiting_times[p.pid] = turnaround_times[p.pid] - p.burst_time

        if not ready_queue and i < n:
            current_time = sorted_proc[i].arrival_time
            ready_queue.append(sorted_proc[i])
            i += 1
            
    print_results(f"Round Robin (RR, Quantum={quantum})", processes, waiting_times, turnaround_times)

if __name__ == "__main__":
    dataset = [
        Process(pid="P1", arrival_time=0, burst_time=8),
        Process(pid="P2", arrival_time=1, burst_time=4),
        Process(pid="P3", arrival_time=2, burst_time=2),
        Process(pid="P4", arrival_time=3, burst_time=1),
        Process(pid="P5", arrival_time=4, burst_time=3)
    ]
    
    simulate_fcfs(dataset)
    simulate_sjf(dataset)
    simulate_rr(dataset, quantum=3)