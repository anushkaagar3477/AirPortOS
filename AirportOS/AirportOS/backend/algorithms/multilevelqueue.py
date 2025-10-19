import json
from heapq import heappush, heappop
from util.data_and_helpers import calculate_metrics 

def schedule_mq(flights, resources):
    """
    Multilevel Queue Scheduling (MQ) - Non-Preemptive between queues.
    Q1 (Priority 1) -> FCFS
    Q2 (Priority 2-3) -> SJF
    Q3 (Priority 4-5) -> FCFS
    """
    all_flights = json.loads(json.dumps(flights))
    all_flights.sort(key=lambda f: f['arrival_time'])

    Q1_heap = [] # (arrival_time, flight_id) for FCFS
    Q2_heap = [] # (turnaround_time, arrival_time, flight_id) for SJF
    Q3_heap = [] # (arrival_time, flight_id) for FCFS
    
    flight_map = {f['flight_id']: f for f in all_flights}
    resource_availability = {r_id: 0 for r_id in resources}
    schedule = []
    current_time = 0
    flight_index = 0
    
    def refill_queues(time):
        nonlocal flight_index
        while flight_index < len(all_flights) and all_flights[flight_index]['arrival_time'] <= time:
            f = all_flights[flight_index]
            f_id = f['flight_id']
            if f['priority_level'] == 1:
                heappush(Q1_heap, (f['arrival_time'], f_id))
            elif f['priority_level'] in (2, 3):
                heappush(Q2_heap, (f['turnaround_time'], f['arrival_time'], f_id))
            else:
                heappush(Q3_heap, (f['arrival_time'], f_id))
            flight_index += 1

    while Q1_heap or Q2_heap or Q3_heap or flight_index < len(all_flights):
        
        next_resource_free_time = min(resource_availability.values())
        next_arrival_time = all_flights[flight_index]['arrival_time'] if flight_index < len(all_flights) else float('inf')
        
        current_time = max(current_time, min(next_resource_free_time, next_arrival_time))
        
        refill_queues(current_time)

        r_id_ready = min(resource_availability, key=resource_availability.get)
        current_time = max(current_time, resource_availability[r_id_ready])
        refill_queues(current_time) 

        selected_flight = None
        f_id = None
        
        # Select job based on strict queue priority (Q1 > Q2 > Q3)
        if Q1_heap:
            _, f_id = heappop(Q1_heap)
        elif Q2_heap:
            _, _, f_id = heappop(Q2_heap)
        elif Q3_heap:
            _, f_id = heappop(Q3_heap)
            
        if f_id:
            selected_flight = flight_map[f_id]
            
            start_time = current_time
            burst_time = selected_flight['turnaround_time']
            end_time = start_time + burst_time
            
            resource_availability[r_id_ready] = end_time
            
            schedule.append({
                'flight_id': f_id,
                'flight_number': selected_flight['flight_number'],
                'resource_id': r_id_ready,
                'start_time': start_time,
                'end_time': end_time,
                'duration': burst_time,
                'arrival_time': selected_flight['arrival_time'],
                'turnaround_time': selected_flight['turnaround_time'],
            })
            current_time = end_time
        
        elif flight_index < len(all_flights) and not (Q1_heap or Q2_heap or Q3_heap):
            current_time = all_flights[flight_index]['arrival_time']
        elif flight_index >= len(all_flights) and not (Q1_heap or Q2_heap or Q3_heap):
             break


    total_time = max(resource_availability.values()) if resource_availability else 0
    metrics = calculate_metrics(schedule, total_time)
    
    return {'schedule': schedule, 'metrics': metrics, 'total_time': total_time}
