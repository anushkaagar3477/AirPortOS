import json
# Relative import to reach the util module (../util is 'backend/util')
from util.data_and_helpers import calculate_metrics 

def schedule_fcfs(flights, resources):
    """
    First-Come-First-Served (FCFS) Scheduling.
    Flights are prioritized strictly by arrival time.
    """
    queue = sorted(json.loads(json.dumps(flights)), key=lambda f: f['arrival_time'])
    resource_availability = {r_id: 0 for r_id in resources}
    schedule = []
    
    for flight in queue:
        # Find the earliest available resource
        r_id = min(resource_availability, key=resource_availability.get)
        
        # Start time is the max of the flight's arrival time and the resource's free time
        start_time = max(flight['arrival_time'], resource_availability[r_id])
        end_time = start_time + flight['turnaround_time']
        
        # Update resource availability
        resource_availability[r_id] = end_time
        
        schedule.append({
            'flight_id': flight['flight_id'],
            'flight_number': flight['flight_number'],
            'resource_id': r_id,
            'start_time': start_time,
            'end_time': end_time,
            'duration': flight['turnaround_time'],
            'arrival_time': flight['arrival_time'],
            'turnaround_time': flight['turnaround_time'],
        })

    total_time = max(resource_availability.values()) if resource_availability else 0
    metrics = calculate_metrics(schedule, total_time)
    
    return {'schedule': schedule, 'metrics': metrics, 'total_time': total_time}
