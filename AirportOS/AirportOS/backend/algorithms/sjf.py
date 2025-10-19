import json
from util.data_and_helpers import calculate_metrics 

def schedule_sjf(flights, resources):
    """
    Shortest Job First (SJF) Scheduling (Non-Preemptive).
    Prioritizes the flight with the minimum turnaround time (burst time) once it arrives.
    """
    all_flights = json.loads(json.dumps(flights))
    all_flights.sort(key=lambda f: f['arrival_time'])

    resource_availability = {r_id: 0 for r_id in resources}
    schedule = []
    current_time = 0
    flight_completion = {f['flight_id']: False for f in all_flights}
    
    while sum(flight_completion.values()) < len(all_flights):
        
        next_resource_free_time = min(resource_availability.values())
        remaining_flights = sorted([f for f in all_flights if not flight_completion[f['flight_id']]], key=lambda f: f['arrival_time'])
        next_arrival_time = remaining_flights[0]['arrival_time'] if remaining_flights else float('inf')
        
        current_time = max(current_time, min(next_resource_free_time, next_arrival_time))

        r_id_ready = None
        for r_id, free_time in resource_availability.items():
            if free_time <= current_time:
                r_id_ready = r_id
                break
        
        if r_id_ready is None and remaining_flights:
            current_time = remaining_flights[0]['arrival_time']
            continue
        elif r_id_ready is None:
            break
            
        available_flights = [f for f in all_flights 
                             if f['arrival_time'] <= current_time and not flight_completion[f['flight_id']]]
        
        if available_flights:
            # SJF Core Logic: Select the flight with the shortest turnaround_time
            selected_flight = min(available_flights, key=lambda f: (f['turnaround_time'], f['arrival_time']))
            selected_flight_id = selected_flight['flight_id']
            
            start_time = current_time
            burst_time = selected_flight['turnaround_time']
            end_time = start_time + burst_time
            
            resource_availability[r_id_ready] = end_time
            flight_completion[selected_flight_id] = True
            
            schedule.append({
                'flight_id': selected_flight_id,
                'flight_number': selected_flight['flight_number'],
                'resource_id': r_id_ready,
                'start_time': start_time,
                'end_time': end_time,
                'duration': burst_time,
                'arrival_time': selected_flight['arrival_time'],
                'turnaround_time': selected_flight['turnaround_time'],
            })
            current_time = end_time
        elif not remaining_flights:
            break
        elif remaining_flights:
            current_time = remaining_flights[0]['arrival_time']
            
    total_time = max(resource_availability.values()) if resource_availability else 0
    metrics = calculate_metrics(schedule, total_time)
    
    return {'schedule': schedule, 'metrics': metrics, 'total_time': total_time}
