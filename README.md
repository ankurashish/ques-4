# CPU Scheduling Simulation, Synchronization & Deadlock Analysis

## 1. Tie-Breaking and Ordering Rules
To ensure all simulation outputs remain fully reproducible, the following execution invariants are applied uniformly across all simulated algorithms:
* **Arrival Priority:** Processes are prioritized primarily based on lower numerical arrival times.
* **Tie-Breaking Convention:** When two or more processes arrive at the exact same time step, the conflict is broken by the order they appear inside the input initialization array (lowest Process ID index first).
* **Preemption Enqueue Sequence (Round Robin):** When a running process finishes its execution quantum, any new processes arriving during that active quantum window are appended to the tail of the ready queue *before* the preempted process is re-enqueued.

---

## 2. Priority Scheduling with Aging Trace

### Starvation Scenario Metrics
* **Starvation Environment Assumption:** A low-priority process (P1, Priority = 1) arrives at time 0. To guarantee real indefinite starvation, it is explicitly assumed that new higher-priority processes (Priority >= 10) continually arrive at fixed operational time intervals indefinitely. Without aging mechanisms, P1 would never receive CPU scheduling cycles within this observation window.
* **Aging Fix Logic:** A waiting process has its scheduling priority numerically incremented by +2 points after every fixed wait interval of 2 time steps.

### Starvation Resolution Trace Table
The trace below uses the strict convention where a **higher numeric value indicates a higher scheduling priority**.

| Time Step | Process P1 Priority | Higher-Priority Queue Arrivals | Status / Actions |
| :--- | :--- | :--- | :--- |
| **0** | 1 | P2 (Priority: 10), P3 (Priority: 12) | P1 sits in ready queue; P3 scheduled. |
| **2** | 3 | P4 (Priority: 15), P5 (Priority: 11) | P1 waits 2 intervals; priority ages +2. |
| **4** | 5 | P6 (Priority: 14) | P1 waits 2 intervals; priority ages +2. |
| **6** | 7 | P7 (Priority: 13) | P1 waits 2 intervals; priority ages +2. |

* **Starvation Identification:** Without aging, **Process P1** would remain starved indefinitely because its priority would stay fixed at 1, keeping it trapped behind the constant arrival stream of higher-priority processes.

---

## 4. Deadlock Analysis

### Backend System Scenario
Consider a concurrent environment within the CampusConnect backend where three running threads (**P1: Grade Submitter, P2: Report Exporter, P3: Backup Engine**) require exclusive access to three separate shared resources (**R1: Database Write Lock, R2: Disk Log Descriptor, R3: Memory Cache Pointer**).

### The Four Necessary Conditions for Deadlock
1. **Mutual Exclusion:** Each resource can only be exclusively allocated to one single process at a time; for instance, the Database Write Lock (R1) cannot be accessed concurrently by multiple threads.
2. **Hold-and-Wait:** A process currently holding allocated resources can request additional resources without releasing its current items. P1 holds R1 while waiting for R2.
3. **No Preemption:** Resources cannot be forcibly taken from a process; a resource like the Disk Log Descriptor (R2) can only be released voluntarily by the thread holding it after completing its task.
4. **Circular Wait:** A closed ring of processes exists where each process waits for a resource held by the next process in the chain. P1 waits for R2 (held by P2), P2 waits for R3 (held by P3), and P3 waits for R1 (held by P1).

### Resource Allocation Graph Representation
The system's execution dependencies are represented textually as directed resource allocation edges below:
* `P1 -> R2` (Requested)
* `R2 -> P2` (Allocated)
* `P2 -> R3` (Requested)
* `R3 -> P3` (Allocated)
* `P3 -> R1` (Requested)
* `R1 -> P1` (Allocated)

### Deadlock Resolution and Prevention Strategy
* **Target Edge for Removal:** The request edge `P3 -> R1` can be safely removed by aborting P3's current transaction request loop. This breaks the closed dependency chain, freeing up resources for the remaining threads to execute.
* **Chosen Prevention Strategy:** **Impose Resource Ordering**. All backend operations are forced to request resources in a strict, globally established linear sequence (e.g., always acquire R1 first, then R2, and finally R3).
* **Strategy Limitation:** Enforcing a strict global resource hierarchy requires developers to know all potential resource needs beforehand. This limits dynamic runtime code calls and can lead to resource underutilization or artificial execution delays if a thread must acquire a high-level lock early despite only needing it at the very end of its transaction lifecycle.