import matplotlib.pyplot as plt
import csv

class Task:
    def __init__(self, taskName, basePriority, duration, waitingTime, impactScore, resourceDemand):
        self.taskName = taskName
        self.basePriority = basePriority
        self.duration = duration
        self.waitingTime = waitingTime
        self.impactScore = impactScore
        self.resourceDemand = resourceDemand

    def adjustedPriority(self, agingFactor, cycleCount, impactWeight=1, resourcePenalty=1):
        agingBonus = agingFactor * (self.waitingTime + cycleCount)
        impactBonus = self.impactScore * impactWeight
        resourcePenaltyValue = sum(self.resourceDemand.values()) * resourcePenalty
        return self.basePriority + agingBonus + impactBonus - resourcePenaltyValue

def canSchedule(task, availableResources):
    for r, demand in task.resourceDemand.items():
        if demand > availableResources.get(r, 0):
            return False
    return True

def addTaskInteractively():
    taskName = input("Task name (e.g., Food Donation, Fundraising): ")
    basePriority = int(input("Base priority (higher is better): "))
    duration = int(input("Duration (in cycles): "))
    waitingTime = int(input("Waiting time (in cycles): "))
    impactScore = int(input("Impact score (1–10): "))
    print("Enter resource demands for this task:")
    budget = int(input("  Budget needed: "))
    staff = int(input("  Staff needed: "))
    transport = int(input("  Transport units needed: "))
    resourceDemand = {"budget": budget, "staff": staff, "transport": transport}
    return Task(taskName, basePriority, duration, waitingTime, impactScore, resourceDemand)

def priorityScheduler(taskList, resourcesAvailable, agingFactor=1, impactWeight=1, resourcePenalty=1, deadlockThreshold=5):
    cycleCount = 0
    executionLog = []
    waitingTimes = {}
    turnaroundTimes = {}
    totalDuration = 0
    queue = list(taskList)
    idleCycles = 0

    while queue:
        queue.sort(key=lambda t: -t.adjustedPriority(agingFactor, cycleCount, impactWeight, resourcePenalty))
        scheduled = None
        for task in queue:
            if canSchedule(task, resourcesAvailable):
                scheduled = task
                break

        if not scheduled:
            idleCycles += 1
            cycleCount += 1
            if idleCycles >= deadlockThreshold:
                print(f"\nDeadlock detected at cycle {cycleCount}")
                victim = max(queue, key=lambda t: sum(t.resourceDemand.values()))
                print(f"Postponing task '{victim.taskName}' to resolve deadlock")
                queue.remove(victim)
                idleCycles = 0
                continue
            continue

        idleCycles = 0
        for r, demand in scheduled.resourceDemand.items():
            resourcesAvailable[r] -= demand

        executionLog.append((scheduled.taskName, cycleCount, scheduled.duration))
        waitingTimes[scheduled.taskName] = cycleCount - scheduled.waitingTime
        turnaroundTimes[scheduled.taskName] = waitingTimes[scheduled.taskName] + scheduled.duration

        cycleCount += scheduled.duration
        totalDuration += scheduled.duration

        for r, demand in scheduled.resourceDemand.items():
            resourcesAvailable[r] += demand

        queue.remove(scheduled)

    avgWaiting = sum(waitingTimes.values()) / len(waitingTimes) if waitingTimes else 0
    avgTurnaround = sum(turnaroundTimes.values()) / len(turnaroundTimes) if turnaroundTimes else 0
    utilization = totalDuration / cycleCount if cycleCount > 0 else 0

    metrics = {
        "Average Waiting Time": avgWaiting,
        "Average Turnaround Time": avgTurnaround,
        "CPU Utilization": utilization,
        "Total Cycles": cycleCount,
        "Deadlock Triggered": idleCycles >= deadlockThreshold
    }

    return executionLog, metrics

def visualizeSchedule(executionLog, title="Priority Schedule Timeline"):
    fig, ax = plt.subplots()
    for i, (taskName, startCycle, duration) in enumerate(executionLog):
        ax.broken_barh([(startCycle, duration)], (i * 10, 9), facecolors='tab:blue')
        ax.text(startCycle + duration / 2, i * 10 + 4, taskName, ha='center', va='center', color='white')
    ax.set_xlabel('Cycle')
    ax.set_yticks([i * 10 + 4 for i in range(len(executionLog))])
    ax.set_yticklabels([task[0] for task in executionLog])
    ax.set_title(title)
    plt.tight_layout()
    plt.show()

def logToFile(executionLog, metrics, filename="priority_log.csv"):
    with open(filename, mode='w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(["Task Name", "Start Cycle", "Duration"])
        for entry in executionLog:
            writer.writerow(entry)
        writer.writerow([])
        for key, val in metrics.items():
            writer.writerow([key, val])

if __name__ == "__main__":
    taskList = []

    print("\nAdd tasks interactively:")
    while True:
        taskList.append(addTaskInteractively())
        more = input("Add another task? (y/n): ").strip().lower()
        if more != 'y':
            break

    print("\nEnter total available resources:")
    resourcesAvailable = {
        "budget": int(input("  Total budget available: ")),
        "staff": int(input("  Total staff available: ")),
        "transport": int(input("  Total transport units available: "))
    }

    prioLog, prioMetrics = priorityScheduler(
        list(taskList),
        resourcesAvailable,
        agingFactor=1,
        impactWeight=1,
        resourcePenalty=1,
        deadlockThreshold=5
    )

    print("\n=== Priority Scheduling with Aging and Deadlock Detection ===")
    for key, val in prioMetrics.items():
        print(f"{key}: {val}")

    visualizeSchedule(prioLog, "Priority Scheduling Timeline")
    logToFile(prioLog, prioMetrics, "priority_log.csv")
