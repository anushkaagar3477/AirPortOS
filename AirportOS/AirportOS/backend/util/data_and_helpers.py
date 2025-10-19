import json
import random
from collections import deque

# --- In-Memory Data Store (Simulating Database Tables) ---
# NOTE: In a production environment, this data would be fetched from a database.
FLIGHTS = []
RESOURCES = {
    'RWY01': {'type': 'Runway', 'id': 'RWY01'},
    'RWY02': {'type': 'Runway', 'id': 'RWY02'},
    'GATE01': {'type': 'Gate', 'id': 'GATE01'},
    'GATE02': {'type': 'Gate', 'id': 'GATE02'},
    'GATE03': {'type': 'Gate', 'id': 'GATE03'},
    'GATE04': {'type': 'Gate', 'id': 'GATE04'}
}
NEXT_FLIGHT_ID = 1001

# --- Utility Functions ---

def generate_flight(arrival, turnaround, priority, flight_type):
    """Generates a new flight object."""
    global NEXT_FLIGHT_ID
    flight = {
        'flight_id': f'FL{NEXT_FLIGHT_ID}',
        'flight_number': f'AOS{NEXT_FLIGHT_ID}',
        'flight_type': flight_type,
        'arrival_time': arrival,
        'turnaround_time': turnaround, # Equivalent to Burst Time
        'priority_level': priority, # Lower is higher priority
        'remaining_time': turnaround,
        'status': 'pending'
    }
    NEXT_FLIGHT_ID += 1
    return flight

def generate_sample_flights(count=25):
    """Generates a diverse set of sample flights."""
    flights = []
    global NEXT_FLIGHT_ID
    NEXT_FLIGHT_ID = 1001
    
    types = ['domestic', 'international', 'domestic', 'domestic', 'international']
    
    for i in range(count):
        arrival = random.randint(0, 50 * (i // 5 + 1)) # Spaced out arrivals
        turnaround = random.randint(10, 40)
        
        if i < 2: # Two high-priority flights initially
            priority = 1
            flight_type = 'vip' if i == 0 else 'emergency'
            turnaround = random.randint(5, 15) # Shorter time for high-prio tasks
        else:
            priority = random.randint(2, 5)
            flight_type = random.choice(types)
        
        flights.append(generate_flight(arrival, turnaround, priority, flight_type))
    
    return flights

def calculate_metrics(schedule_data, total_time):
    """Calculates Average Waiting Time, Turnaround Time, and Resource Utilization."""
    
    if not schedule_data:
        return {
            "avg_waiting_time": 0.0,
            "avg_turnaround_time": 0.0,
            "resource_utilization": 0.0,
            "total_throughput": 0
        }

    # Extract performance data from the schedule
    flight_performance = {}
    for entry in schedule_data:
        f_id = entry['flight_id']
        if f_id not in flight_performance:
            flight_performance[f_id] = {
                'arrival_time': entry['arrival_time'],
                'completion_time': entry['end_time'],
                'total_turnaround_time': entry['turnaround_time'],
                'total_waiting_time': 0, 
                'start_time': entry['start_time'] 
            }
        else:
            # Update completion time for multi-segment flights (like RR)
            flight_performance[f_id]['completion_time'] = max(flight_performance[f_id]['completion_time'], entry['end_time'])
            # Update start time (important for correct waiting time calculation)
            flight_performance[f_id]['start_time'] = min(flight_performance[f_id]['start_time'], entry['start_time'])


    total_waiting_time = 0
    total_turnaround_time = 0
    
    for f_id, metrics in flight_performance.items():
        # TAT = Completion Time - Arrival Time
        tat = metrics['completion_time'] - metrics['arrival_time']
        
        # Waiting Time = TAT - Total Burst Time (Original Turnaround Time)
        wait = tat - metrics['total_turnaround_time']
        
        metrics['total_waiting_time'] = wait
        
        total_waiting_time += wait
        total_turnaround_time += tat
        
    num_flights = len(flight_performance)
    
    # Calculate resource utilization
    # Total Time In Use = Sum of (End Time - Start Time) for all schedule entries
    total_time_in_use = sum(entry['duration'] for entry in schedule_data)
    
    # Total Available Time = Total Time * Number of Resources (Runways + Gates)
    num_resources = len(RESOURCES)
    total_available_time = total_time * num_resources
    
    utilization = (total_time_in_use / total_available_time) * 100 if total_available_time > 0 else 0
    
    return {
        "avg_waiting_time": round(total_waiting_time / num_flights, 2) if num_flights else 0.0,
        "avg_turnaround_time": round(total_turnaround_time / num_flights, 2) if num_flights else 0.0,
        "resource_utilization": round(utilization, 2),
        "total_throughput": num_flights
    }

# Initialize with sample data upon import
FLIGHTS.extend(generate_sample_flights())
