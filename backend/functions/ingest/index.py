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
SEARCH_RADIUS_KM = 50


def get_openaq_api_key():
    """Retrieve OpenAQ API key from SSM Parameter Store."""
    try:
        response = ssm.get_parameter(Name=OPENAQ_API_KEY_PARAM, WithDecryption=True)
        return response['Parameter']['Value']
    except Exception as e:
        print(f"Error retrieving API key: {e}")
        raise


def find_nearby_stations(lat, lon, radius_km, api_key):
    """
    Find PM2.5 monitoring stations near coordinates.
    
    Returns list of stations with id, name, coordinates.
    """
    headers = {'X-API-Key': api_key}
    params = {
        'coordinates': f'{lat},{lon}',
        'radius': radius_km * 1000,  # API expects meters
        'parameter': 'pm25',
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
    Get latest PM2.5 reading for a station.
    
    Returns dict with pm25 value and timestamp, or None if unavailable.
    """
    headers = {'X-API-Key': api_key}
    params = {
        'location_id': station_id,
        'parameter': 'pm25',
        'limit': 1,
        'order_by': 'datetime',
        'sort_order': 'desc'
    }
    
    try:
        response = requests.get(
            f'{OPENAQ_BASE_URL}/measurements',
            headers=headers,
            params=params,
            timeout=10
        )
        response.raise_for_status()
        data = response.json()
        
        results = data.get('results', [])
        if not results:
            return None
        
        measurement = results[0]
        return {
            'pm25': float(measurement['value']),
            'timestamp': measurement['date']['utc']
        }
    
    except (requests.RequestException, KeyError, ValueError) as e:
        print(f"Error fetching reading for station {station_id}: {e}")
        return None


def process_ground(ground, api_key, grounds_table, stations_table, readings_table):
    """Process a single ground: find nearest station and store reading."""
    ground_id = ground['groundId']
    # Convert Decimal to float for calculations
    ground_lat = float(ground['latitude']) if isinstance(ground['latitude'], Decimal) else ground['latitude']
    ground_lon = float(ground['longitude']) if isinstance(ground['longitude'], Decimal) else ground['longitude']
    
    print(f"Processing ground: {ground['name']}")
    
    # Find nearby stations
    stations = find_nearby_stations(ground_lat, ground_lon, SEARCH_RADIUS_KM, api_key)
    
    if not stations:
        print(f"No stations found near {ground['name']}")
        return False
    
    # Find nearest station
    nearest_station = None
    nearest_distance = float('inf')
    
    for station in stations:
        distance = haversine_distance(
            ground_lat, ground_lon,
            station['latitude'], station['longitude']
        )
        
        if distance < nearest_distance:
            nearest_distance = distance
            nearest_station = station
    
    if not nearest_station:
        print(f"Could not determine nearest station for {ground['name']}")
        return False
    
    print(f"Nearest station: {nearest_station['name']} ({nearest_distance} km)")
    
    # Get latest reading
    reading = get_latest_reading(nearest_station['id'], api_key)
    
    if not reading:
        print(f"No reading available from {nearest_station['name']}")
        return False
    
    # Calculate data age
    reading_time = datetime.fromisoformat(reading['timestamp'].replace('Z', '+00:00'))
    now = datetime.now(timezone.utc)
    data_age_minutes = int((now - reading_time).total_seconds() / 60)
    
    # Calculate staleness and confidence
    staleness = categorize_staleness(data_age_minutes)
    confidence = calculate_confidence(nearest_distance, data_age_minutes)
    
    # Prepare reading record
    timestamp = now.isoformat()
    reading_record = {
        'groundId': ground_id,
        'timestamp': timestamp,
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
            'lastSeen': timestamp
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
