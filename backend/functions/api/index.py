"""Lambda function to serve air quality recommendations API."""
import json
import os
import sys
from datetime import datetime
from decimal import Decimal

import boto3
import requests

# Add parent directory to import shared modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'shared'))

try:
    from forecast import parse_forecast, find_best_window, generate_recommendation, get_pm25_category
    from confidence import get_confidence_level
except ImportError:
    # If running in Lambda with layer, try different path
    from forecast import parse_forecast, find_best_window, generate_recommendation, get_pm25_category
    from confidence import get_confidence_level

# Initialize AWS clients
dynamodb = boto3.resource('dynamodb')

# Environment variables
GROUNDS_TABLE = os.environ['GROUNDS_TABLE']
STATIONS_TABLE = os.environ['STATIONS_TABLE']
READINGS_TABLE = os.environ['READINGS_TABLE']

# Open-Meteo API
OPEN_METEO_URL = 'https://air-quality-api.open-meteo.com/v1/air-quality'


class DecimalEncoder(json.JSONEncoder):
    """JSON encoder for Decimal types."""
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        return super(DecimalEncoder, self).default(obj)


def get_latest_reading(ground_id, readings_table):
    """Get the most recent reading for a ground."""
    try:
        response = readings_table.query(
            KeyConditionExpression='groundId = :gid',
            ExpressionAttributeValues={':gid': ground_id},
            ScanIndexForward=False,  # Sort descending by timestamp
            Limit=1
        )
        
        items = response.get('Items', [])
        return items[0] if items else None
    
    except Exception as e:
        print(f"Error querying reading for {ground_id}: {e}")
        return None


def get_forecast(lat, lon):
    """Get 48-hour air quality forecast from Open-Meteo."""
    params = {
        'latitude': lat,
        'longitude': lon,
        'hourly': 'pm2_5',
        'forecast_days': 2
    }
    
    try:
        response = requests.get(OPEN_METEO_URL, params=params, timeout=10)
        response.raise_for_status()
        return response.json()
    
    except requests.RequestException as e:
        print(f"Error fetching forecast for ({lat}, {lon}): {e}")
        return None


def process_ground(ground, readings_table, stations_table):
    """Process a single ground and generate recommendation."""
    ground_id = ground['groundId']
    ground_name = ground['name']
    # Convert Decimal to float for calculations
    ground_lat = float(ground['latitude']) if isinstance(ground['latitude'], Decimal) else ground['latitude']
    ground_lon = float(ground['longitude']) if isinstance(ground['longitude'], Decimal) else ground['longitude']
    
    # Get latest reading
    reading = get_latest_reading(ground_id, readings_table)
    
    if not reading:
        print(f"No reading available for {ground_name}")
        return None
    
    # Get station coordinates
    station_id = reading.get('stationId')
    station_coords = None
    if station_id:
        try:
            station_response = stations_table.get_item(Key={'stationId': station_id})
            if 'Item' in station_response:
                station = station_response['Item']
                station_coords = {
                    'lat': float(station.get('latitude', 0)),
                    'lon': float(station.get('longitude', 0))
                }
        except Exception as e:
            print(f"Error fetching station coordinates: {e}")
    
    # Get forecast
    forecast_data = get_forecast(ground_lat, ground_lon)
    
    if not forecast_data:
        print(f"No forecast available for {ground_name}")
        forecast_data = None
    
    # Parse forecast and find best window
    best_window = None
    if forecast_data:
        forecast_hours = parse_forecast(forecast_data)
        best_window = find_best_window(forecast_hours, exclude_dark=True)
    
    # Generate recommendation
    confidence = float(reading.get('confidence', 0))
    recommendation = generate_recommendation(ground_name, best_window, confidence)
    
    # Calculate adjusted score (lower is better)
    if best_window:
        adjusted_score = best_window['avg_pm25'] * (1 + (100 - confidence) / 100)
    else:
        adjusted_score = 999.0  # High penalty for no forecast
    
    # Build response object
    pm25_value = float(reading.get('pm25', 0))
    result = {
        'groundId': ground_id,
        'name': ground_name,
        'coordinates': {
            'lat': ground_lat,
            'lon': ground_lon
        },
        'current': {
            'pm25': pm25_value,
            'pm25Category': get_pm25_category(pm25_value),
            'stationName': reading.get('stationName', 'Unknown'),
            'stationCoordinates': station_coords,
            'distance': float(reading.get('distance', 0)),
            'readingTimestamp': reading.get('readingTimestamp', reading.get('timestamp', '')),
            'dataAge': int(reading.get('dataAge', 0)),
            'staleness': reading.get('staleness', 'unknown'),
            'confidence': confidence,
            'confidenceLevel': get_confidence_level(confidence)
        },
        'forecast': {},
        'adjustedScore': adjusted_score
    }
    
    # Add forecast if available
    if best_window:
        result['forecast'] = {
            'bestWindow': {
                'start': best_window['start_time'].isoformat(),
                'end': best_window['end_time'].isoformat(),
                'avgPm25': best_window['avg_pm25']
            },
            'recommendation': recommendation
        }
    else:
        result['forecast'] = {
            'bestWindow': None,
            'recommendation': recommendation
        }
    
    return result


def lambda_handler(event, context):
    """Main Lambda handler for /recommendations endpoint."""
    print("Processing recommendations request")
    
    try:
        # Get DynamoDB tables
        grounds_table = dynamodb.Table(GROUNDS_TABLE)
        stations_table = dynamodb.Table(STATIONS_TABLE)
        readings_table = dynamodb.Table(READINGS_TABLE)
        
        # Scan all grounds
        response = grounds_table.scan()
        grounds = response.get('Items', [])
        
        print(f"Found {len(grounds)} grounds")
        
        # Process each ground
        results = []
        for ground in grounds:
            result = process_ground(ground, readings_table, stations_table)
            if result:
                results.append(result)
        
        # Sort by adjusted score (lower is better)
        results.sort(key=lambda x: x['adjustedScore'])
        
        # Build response
        response_body = {
            'grounds': results,
            'metadata': {
                'timestamp': datetime.utcnow().isoformat() + 'Z',
                'groundCount': len(results)
            }
        }
        
        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Methods': 'GET, OPTIONS',
                'Access-Control-Allow-Headers': 'Content-Type'
            },
            'body': json.dumps(response_body, cls=DecimalEncoder)
        }
    
    except Exception as e:
        print(f"Error processing request: {e}")
        return {
            'statusCode': 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({'error': 'Internal server error'})
        }
