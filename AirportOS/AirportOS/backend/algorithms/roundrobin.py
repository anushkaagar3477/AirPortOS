import json
from collections import deque
from util.data_and_helpers import calculate_metrics 

def schedule_rr(flights, resources, quantum=10):
    """
    Round Robin (RR) Scheduling (Preemptive).
    Each flight gets a fixed time quantum (10 min). If not finished, it's re-queued.
    """
    all_flights = json.loads(json.dumps(flights))
    for f in all_flights:
        f['remaining_time'] = f['turnaround_time']
        
    ready_queue = deque(sorted(all_flights, key=lambda f: f['arrival_time']))
    
    resource_availability = {r_id: 0 for r_id in resources}
    schedule = []
    current_time = 0
    waiting_queue = deque()

    while ready_queue or waiting_queue:
        
        # 1. Move newly arrived flights from ready_queue to waiting_queue
        while ready_queue and ready_queue[0]['arrival_time'] <= current_time:
            waiting_queue.append(ready_queue.popleft())
        
        resource_was_busy = False
        
        # 2. Iterate through resources to check for availability
        for r_id in sorted(resources.keys()): 
            if resource_availability[r_id] <= current_time and waiting_queue:
                resource_was_busy = True
                flight = waiting_queue.popleft()
                f_id = flight['flight_id']
                
                time_slice = min(quantum, flight['remaining_time'])
                
                start_time = current_time
                end_time = start_time + time_slice
                
                flight['remaining_time'] -= time_slice
                resource_availability[r_id] = end_time
                current_time = end_time 
                
                schedule.append({
                    'flight_id': f_id,
                    'flight_number': flight['flight_number'],
                    'resource_id': r_id,
                    'start_time': start_time,
                    'end_time': end_time,
                    'duration': time_slice,
                    'arrival_time': flight['arrival_time'],
                    'turnaround_time': flight['turnaround_time'],
                })

                if flight['remaining_time'] > 0:
                    # Check for new arrivals before requeueing the current flight
                    while ready_queue and ready_queue[0]['arrival_time'] <= current_time:
                        waiting_queue.append(ready_queue.popleft())
                    waiting_queue.append(flight)
        
        # 3. Time Advancement Logic
        if not waiting_queue and not ready_queue:
            break
        
        if not resource_was_busy and (waiting_queue or ready_queue):
            next_resource_free_time = min(resource_availability.values())
            next_arrival_time = ready_queue[0]['arrival_time'] if ready_queue else float('inf')
            current_time = max(current_time, min(next_resource_free_time, next_arrival_time))


    total_time = max(s['end_time'] for s in schedule) if schedule else 0
    metrics = calculate_metrics(schedule, total_time)
    
    return {'schedule': schedule, 'metrics': metrics, 'total_time': total_time}
