"""Lambda function to ingest air quality data from OpenAQ."""
import json
import os
import sys
from datetime import datetime, timezone, timedelta
from decimal import Decimal

import boto3
import requests

# Add parent directory to import shared modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'shared'))

try:
    from distance import haversine_distance
    from staleness import categorize_staleness
    from confidence import calculate_confidence
except ImportError:
    # If running in Lambda with layer, try different path
    from distance import haversine_distance
    from staleness import categorize_staleness
    from confidence import calculate_confidence

# Initialize AWS clients
dynamodb = boto3.resource('dynamodb')
ssm = boto3.client('ssm')

# Environment variables
GROUNDS_TABLE = os.environ['GROUNDS_TABLE']
STATIONS_TABLE = os.environ['STATIONS_TABLE']
READINGS_TABLE = os.environ['READINGS_TABLE']
OPENAQ_API_KEY_PARAM = os.environ['OPENAQ_API_KEY_PARAM']

# OpenAQ API configuration
OPENAQ_BASE_URL = 'https://api.openaq.org/v3'
SEARCH_RADIUS_M = 25000  # 25 km max for OpenAQ v3


def get_openaq_api_key():
    """Retrieve OpenAQ API key from SSM Parameter Store."""
    try:
        response = ssm.get_parameter(Name=OPENAQ_API_KEY_PARAM, WithDecryption=True)
        return response['Parameter']['Value']
    except Exception as e:
        print(f"Error retrieving API key: {e}")
        raise


def find_nearby_stations(lat, lon, radius_m, api_key):
    """
    Find PM2.5 monitoring stations near coordinates.
    
    Returns list of stations with id, name, coordinates.
    """
    headers = {'X-API-Key': api_key}
    params = {
        'coordinates': f'{lat},{lon}',
        'radius': radius_m,  # meters
        'parameters_id': 2,  # PM2.5 parameter ID in OpenAQ v3
        'limit': 10
    }
    
    try:
        response = requests.get(
            f'{OPENAQ_BASE_URL}/locations',
            headers=headers,
            params=params,
            timeout=10
        )
        response.raise_for_status()
        data = response.json()
        
        stations = []
        for location in data.get('results', []):
            stations.append({
                'id': str(location['id']),
                'name': location.get('name', 'Unknown Station'),
                'latitude': location['coordinates']['latitude'],
                'longitude': location['coordinates']['longitude']
            })
        
        return stations
    
    except requests.RequestException as e:
        print(f"Error fetching stations: {e}")
        return []


def get_latest_reading(station_id, api_key):
    """
    Get latest PM2.5 reading for a station using OpenAQ v3.
    
    Returns dict with pm25 value and timestamp, or None if unavailable.
    """
    headers = {'X-API-Key': api_key}
    
    try:
        # Get sensor info first to identify PM2.5 sensor
        sensors_response = requests.get(
            f'{OPENAQ_BASE_URL}/locations/{station_id}',
            headers=headers,
            timeout=10
        )
        sensors_response.raise_for_status()
        location_data = sensors_response.json()
        
        # Find PM2.5 sensor ID (parameters_id=2)
        pm25_sensor_ids = []
        for result in location_data.get('results', []):
            for sensor in result.get('sensors', []):
                if sensor.get('parameter', {}).get('id') == 2:
                    pm25_sensor_ids.append(sensor['id'])
        
        if not pm25_sensor_ids:
            print(f"No PM2.5 sensors found for station {station_id}")
            return None
        
        # Now get latest readings
        latest_response = requests.get(
            f'{OPENAQ_BASE_URL}/locations/{station_id}/latest',
            headers=headers,
            timeout=10
        )
        latest_response.raise_for_status()
        latest_data = latest_response.json()
        
        # Find reading from PM2.5 sensor
        for measurement in latest_data.get('results', []):
            if measurement.get('sensorsId') in pm25_sensor_ids:
                return {
                    'pm25': float(measurement['value']),
                    'timestamp': measurement['datetime']['utc']
                }
        
        print(f"No PM2.5 measurement found in latest results for station {station_id}")
        return None
    
    except (requests.RequestException, KeyError, ValueError) as e:
        print(f"Error fetching reading for station {station_id}: {e}")
        return None


def process_ground(ground, api_key, grounds_table, stations_table, readings_table):
    """Process a single ground: find nearest station with recent data and store reading."""
    ground_id = ground['groundId']
    # Convert Decimal to float for calculations
    ground_lat = float(ground['latitude']) if isinstance(ground['latitude'], Decimal) else ground['latitude']
    ground_lon = float(ground['longitude']) if isinstance(ground['longitude'], Decimal) else ground['longitude']
    
    print(f"Processing ground: {ground['name']}")
    
    # Find nearby stations
    stations = find_nearby_stations(ground_lat, ground_lon, SEARCH_RADIUS_M, api_key)
    
    if not stations:
        print(f"No PM2.5 stations found within 25 km of {ground['name']}")
        return False
    
    # Calculate distances and sort by nearest
    stations_with_distance = []
    for station in stations:
        distance = haversine_distance(
            ground_lat, ground_lon,
            station['latitude'], station['longitude']
        )
        stations_with_distance.append({
            'station': station,
            'distance': distance
        })
    
    stations_with_distance.sort(key=lambda x: x['distance'])
    
    # Try each station in order of distance, skip those with stale data
    now = datetime.now(timezone.utc)
    max_age_hours = 24
    
    for item in stations_with_distance:
        station = item['station']
        distance = item['distance']
        
        print(f"Trying station: {station['name']} ({distance:.1f} km)")
        
        # Get latest reading
        reading = get_latest_reading(station['id'], api_key)
        
        if not reading:
            print(f"  No reading available from {station['name']}")
            continue
        
        # Check if reading is recent enough
        try:
            reading_time = datetime.fromisoformat(reading['timestamp'].replace('Z', '+00:00'))
            data_age_hours = (now - reading_time).total_seconds() / 3600
            
            if data_age_hours > max_age_hours:
                print(f"  Reading too old ({data_age_hours:.1f} hours), skipping")
                continue
            
            # Found a good station with recent data
            print(f"  Valid reading found (age: {data_age_hours:.1f} hours)")
            nearest_station = station
            nearest_distance = distance
            break
            
        except (ValueError, AttributeError) as e:
            print(f"  Invalid timestamp from {station['name']}: {e}")
            continue
    else:
        # No station with recent data found
        print(f"No station within 25 km has reading from last 24 hours for {ground['name']}")
        return False
    
    # Store the station's actual reading timestamp
    reading_time = datetime.fromisoformat(reading['timestamp'].replace('Z', '+00:00'))
    reading_timestamp = reading['timestamp']
    
    # Calculate data age from station's last report
    data_age_minutes = int((now - reading_time).total_seconds() / 60)
    
    # Calculate staleness and confidence
    staleness = categorize_staleness(data_age_minutes)
    confidence = calculate_confidence(nearest_distance, data_age_minutes)
    
    # Prepare reading record
    ingest_timestamp = now.isoformat()
    reading_record = {
        'groundId': ground_id,
        'timestamp': ingest_timestamp,
        'readingTimestamp': reading_timestamp,  # Station's actual reading time
        'stationId': nearest_station['id'],
        'stationName': nearest_station['name'],
        'distance': Decimal(str(nearest_distance)),
        'pm25': Decimal(str(reading['pm25'])),
        'dataAge': data_age_minutes,
        'staleness': staleness,
        'confidence': Decimal(str(confidence)),
        'expiresAt': int((now + timedelta(hours=24)).timestamp())
    }
    
    # Store reading
    try:
        readings_table.put_item(Item=reading_record)
        print(f"Stored reading: PM2.5={reading['pm25']}, staleness={staleness}, confidence={confidence}")
        
        # Update stations table
        stations_table.put_item(Item={
            'stationId': nearest_station['id'],
            'name': nearest_station['name'],
            'latitude': Decimal(str(nearest_station['latitude'])),
            'longitude': Decimal(str(nearest_station['longitude'])),
            'lastSeen': ingest_timestamp
        })
        
        return True
    
    except Exception as e:
        print(f"Error storing reading: {e}")
        return False


def lambda_handler(event, context):
    """Main Lambda handler."""
    print("Starting air quality data ingest")
    
    try:
        # Get API key
        api_key = get_openaq_api_key()
        
        # Get DynamoDB tables
        grounds_table = dynamodb.Table(GROUNDS_TABLE)
        stations_table = dynamodb.Table(STATIONS_TABLE)
        readings_table = dynamodb.Table(READINGS_TABLE)
        
        # Scan all grounds
        response = grounds_table.scan()
        grounds = response.get('Items', [])
        
        print(f"Found {len(grounds)} grounds to process")
        
        # Process each ground
        success_count = 0
        failure_count = 0
        
        for ground in grounds:
            if process_ground(ground, api_key, grounds_table, stations_table, readings_table):
                success_count += 1
            else:
                failure_count += 1
        
        print(f"Ingest complete: {success_count} successful, {failure_count} failed")
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'message': 'Ingest complete',
                'success': success_count,
                'failed': failure_count
            })
        }
    
    except Exception as e:
        print(f"Fatal error in ingest: {e}")
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }
