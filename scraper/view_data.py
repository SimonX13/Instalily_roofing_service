#!/usr/bin/env python3
"""
Utility script to view scraped contractor data from JSON file
"""

import json
from pathlib import Path

def view_contractors():
    """View contractors from JSON file"""
    data_dir = Path(__file__).parent / "data"
    json_file = data_dir / "contractors.json"
    
    if not json_file.exists():
        print("No contractors.json file found. Run the scraper first.")
        return
    
    with open(json_file, 'r') as f:
        contractors = json.load(f)
    
    print(f"Found {len(contractors)} contractors in JSON file\n")
    
    for i, contractor in enumerate(contractors, 1):
        print(f"=== Contractor {i} ===")
        print(f"Name: {contractor.get('name', 'N/A')}")
        print(f"Address: {contractor.get('address', 'N/A')}")
        print(f"Phone: {contractor.get('phone', 'N/A')}")
        print(f"Email: {contractor.get('email', 'N/A')}")
        print(f"Website: {contractor.get('website', 'N/A')}")
        print(f"Rating: {contractor.get('rating', 'N/A')}")
        print(f"Review Count: {contractor.get('review_count', 'N/A')}")
        print(f"Certifications: {contractor.get('certifications', [])}")
        print(f"Services: {contractor.get('services', [])}")
        print(f"Specialties: {contractor.get('specialties', [])}")
        print(f"Coverage Areas: {contractor.get('coverage_areas', [])}")
        print(f"Scraped At: {contractor.get('scraped_at', 'N/A')}")
        print("-" * 50)

def export_to_csv():
    """Export contractors to CSV file"""
    import csv
    
    data_dir = Path(__file__).parent / "data"
    json_file = data_dir / "contractors.json"
    csv_file = data_dir / "contractors.csv"
    
    if not json_file.exists():
        print("No contractors.json file found. Run the scraper first.")
        return
    
    with open(json_file, 'r') as f:
        contractors = json.load(f)
    
    if not contractors:
        print("No contractors to export.")
        return
    
    # Get all possible fields
    all_fields = set()
    for contractor in contractors:
        all_fields.update(contractor.keys())
    
    # Write CSV
    with open(csv_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=sorted(all_fields))
        writer.writeheader()
        writer.writerows(contractors)
    
    print(f"Exported {len(contractors)} contractors to {csv_file}")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "csv":
        export_to_csv()
    else:
        view_contractors()
