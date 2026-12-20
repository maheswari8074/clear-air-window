#!/usr/bin/env python3
"""Seed grounds table from config/grounds.json."""
import json
import sys
import boto3
import os
from decimal import Decimal

def seed_grounds(table_name, config_file='config/grounds.json'):
    """Load grounds from config and insert into DynamoDB."""
    # Read config
    with open(config_file, 'r') as f:
        config = json.load(f, parse_float=Decimal)
    
    grounds = config.get('grounds', [])
    
    if not grounds:
        print("No grounds found in config file")
        return
    
    # Initialize DynamoDB
    dynamodb = boto3.resource('dynamodb')
    table = dynamodb.Table(table_name)
    
    # Insert each ground
    success_count = 0
    for ground in grounds:
        try:
            table.put_item(Item={
                'groundId': ground['id'],
                'name': ground['name'],
                'latitude': ground['latitude'],  # Already Decimal from parse_float
                'longitude': ground['longitude']  # Already Decimal from parse_float
            })
            print(f"✓ Inserted: {ground['name']}")
            success_count += 1
        except Exception as e:
            print(f"✗ Failed to insert {ground['name']}: {e}")
    
    print(f"\nSeeded {success_count}/{len(grounds)} grounds successfully")

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python seed-grounds.py <table-name>")
        print("Example: python seed-grounds.py clearairwindow-grounds-dev")
        sys.exit(1)
    
    table_name = sys.argv[1]
    seed_grounds(table_name)
