import json
import time
from flask import Flask, jsonify, request

# Import data and helpers from the util folder
from util.data_and_helpers import (
    FLIGHTS, RESOURCES, 
    generate_flight, calculate_metrics
)

# --- NEW: Import all scheduling algorithms from the new package ---
from algorithms import fcfs, sjf, priority, roundrobin, multilevelqueue

# --- Flask App Setup ---
app = Flask(__name__)

# --- Core Scheduling Engine Mappings ---
# Each key maps to the corresponding function imported from the algorithms package.
ALGORITHMS = {
    'FCFS': fcfs.schedule_fcfs,
    'SJF': sjf.schedule_sjf,
    'Priority': priority.schedule_priority,
    # Round Robin needs the quantum argument, which is handled inside the module's exposed function
    'Round Robin': roundrobin.schedule_rr, 
    'Multilevel Queue': multilevelqueue.schedule_mq
}


# --- API Endpoints (These remain largely unchanged) ---

@app.route('/api/flights', methods=['GET'])
def get_flights():
    """Returns all flights in the system."""
    return jsonify(FLIGHTS)

@app.route('/api/flights', methods=['POST'])
def add_flight():
    """Adds a new flight manually or via bulk upload."""
    global FLIGHTS 
    data = request.get_json()
    if isinstance(data, list):
        # Bulk upload (replaces existing flights for fresh testing)
        FLIGHTS.clear() 
        
        for flight_data in data:
            try:
                arrival = int(flight_data['arrival_time'])
                turnaround = int(flight_data['turnaround_time'])
                priority = int(flight_data['priority_level'])
                flight_type = flight_data['flight_type']
                FLIGHTS.append(generate_flight(arrival, turnaround, priority, flight_type))
            except Exception as e:
                return jsonify({"error": f"Invalid flight data format: {e}"}), 400
        return jsonify({"message": f"Successfully loaded {len(FLIGHTS)} flights."}), 201
    else:
        # Single flight
        try:
            arrival = int(data['arrival_time'])
            turnaround = int(data['turnaround_time'])
            priority = int(data['priority_level'])
            flight_type = data['flight_type']
            new_flight = generate_flight(arrival, turnaround, priority, flight_type)
            FLIGHTS.append(new_flight)
            return jsonify(new_flight), 201
        except Exception as e:
            return jsonify({"error": f"Invalid input format for single flight: {e}"}), 400

@app.route('/api/flights/<flight_id>', methods=['DELETE'])
def delete_flight(flight_id):
    """Deletes a flight from the system."""
    global FLIGHTS
    initial_len = len(FLIGHTS)
    FLIGHTS[:] = [f for f in FLIGHTS if f['flight_id'] != flight_id]
    
    if len(FLIGHTS) < initial_len:
        return jsonify({"message": f"Flight {flight_id} deleted."}), 200
    return jsonify({"error": f"Flight {flight_id} not found."}), 404

@app.route('/api/schedule/<algorithm_name>', methods=['GET'])
def get_schedule(algorithm_name):
    """Calculates and returns the schedule using the specified algorithm."""
    algorithm = ALGORITHMS.get(algorithm_name)
    if not algorithm:
        return jsonify({"error": "Invalid scheduling algorithm specified."}), 404
    
    if not FLIGHTS:
        return jsonify({"schedule": [], "metrics": calculate_metrics([], 0), "total_time": 0})
        
    try:
        start_time = time.time()
        # Note: We pass a copy of FLIGHTS via JSON serialization to prevent modification
        result = algorithm(json.loads(json.dumps(FLIGHTS)), RESOURCES)
        end_time = time.time()
        
        result['metrics']['execution_time_ms'] = round((end_time - start_time) * 1000, 3)
        
        return jsonify(result), 200
    except Exception as e:
        print(f"Scheduling error: {e}")
        return jsonify({"error": f"An error occurred during scheduling: {str(e)}"}), 500

@app.route('/api/reschedule/emergency', methods=['POST'])
def add_emergency_and_reschedule():
    """Adds a high-priority emergency flight and triggers a reschedule."""
    global FLIGHTS 
    data = request.get_json()
    
    # 1. Add emergency flight with high priority and immediate arrival
    try:
        emergency_flight = generate_flight(
            arrival=0, 
            turnaround=int(data.get('turnaround_time', 10)),
            priority=1, 
            flight_type='emergency'
        )
        FLIGHTS.append(emergency_flight)
    except:
        return jsonify({"error": "Invalid turnaround time for emergency flight."}), 400

    # 2. Reschedule using the requested algorithm
    algorithm_name = data.get('algorithm', 'Priority')
    algorithm = ALGORITHMS.get(algorithm_name)
    
    if not algorithm:
        FLIGHTS[:] = [f for f in FLIGHTS if f['flight_id'] != emergency_flight['flight_id']]
        return jsonify({"error": "Invalid scheduling algorithm specified for rescheduling."}), 404

    try:
        start_time = time.time()
        result = algorithm(json.loads(json.dumps(FLIGHTS)), RESOURCES)
        end_time = time.time()
        
        result['metrics']['execution_time_ms'] = round((end_time - start_time) * 1000, 3)
        result['emergency_flight_id'] = emergency_flight['flight_id']
        result['message'] = f"Emergency flight {emergency_flight['flight_id']} added and schedule re-calculated using {algorithm_name}."
        
        return jsonify(result), 200
    except Exception as e:
        print(f"Emergency rescheduling error: {e}")
        FLIGHTS[:] = [f for f in FLIGHTS if f['flight_id'] != emergency_flight['flight_id']]
        return jsonify({"error": f"An error occurred during emergency rescheduling: {str(e)}"}), 500


if __name__ == '__main__':
    @app.after_request
    def after_request(response):
        response.headers.add('Access-Control-Allow-Origin', '*')
        response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
        response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE')
        return response
        
    app.run(debug=True, port=5000)
