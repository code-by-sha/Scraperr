"""
Export utilities for generating CSV, Excel, and JSON files.
"""
import csv
import io
from typing import List
from openpyxl import Workbook

from app.models.business import Business


class DataExporter:
    """Export scraped data to various formats."""
    
    @staticmethod
    def to_csv(businesses: List[Business]) -> str:
        """
        Export businesses to CSV format.
        
        Args:
            businesses: List of business objects
            
        Returns:
            CSV string
        """
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write header
        writer.writerow([
            'Name', 'Category', 'Phone', 'Email', 'Website',
            'Rating', 'Reviews', 'Address', 'Latitude', 'Longitude',
            'Google Maps URL', 'Opening Hours', 'Photos Count',
            'Owner Claimed', 'Scraped At'
        ])
        
        # Write data
        for business in businesses:
            writer.writerow([
                business.name,
                business.category,
                f"'{business.phone}" if business.phone else '',  # Prefix to preserve leading zeros
                business.email,
                business.website,
                business.rating,
                business.reviews,
                business.address,
                business.latitude,
                business.longitude,
                business.google_maps_url,
                business.opening_hours,
                business.photos_count,
                'Yes' if business.owner_claimed else 'No',
                business.scraped_at.isoformat() if business.scraped_at else ''
            ])
        
        return output.getvalue()
    
    @staticmethod
    def to_excel(businesses: List[Business]) -> bytes:
        """
        Export businesses to Excel format.
        
        Args:
            businesses: List of business objects
            
        Returns:
            Excel file bytes
        """
        wb = Workbook()
        ws = wb.active
        ws.title = "Businesses"
        
        # Write header
        headers = [
            'Name', 'Category', 'Phone', 'Email', 'Website',
            'Rating', 'Reviews', 'Address', 'Latitude', 'Longitude',
            'Google Maps URL', 'Opening Hours', 'Photos Count',
            'Owner Claimed', 'Scraped At'
        ]
        ws.append(headers)
        
        # Write data
        for business in businesses:
            row_data = [
                business.name,
                business.category,
                f"'{business.phone}" if business.phone else '',  # Prefix with ' to force text format
                business.email,
                business.website,
                business.rating,
                business.reviews,
                business.address,
                business.latitude,
                business.longitude,
                business.google_maps_url,
                business.opening_hours,
                business.photos_count,
                'Yes' if business.owner_claimed else 'No',
                business.scraped_at.isoformat() if business.scraped_at else ''
            ]
            ws.append(row_data)
            
        # Format phone column as text (column C)
        for row in range(2, len(businesses) + 2):  # Skip header
            cell = ws.cell(row=row, column=3)  # Column C (Phone)
            cell.number_format = '@'  # Text format
        
        # Save to bytes
        output = io.BytesIO()
        wb.save(output)
        output.seek(0)
        
        return output.getvalue()
    
    @staticmethod
    def to_json(businesses: List[Business]) -> List[dict]:
        """
        Export businesses to JSON format.
        
        Args:
            businesses: List of business objects
            
        Returns:
            List of business dictionaries
        """
        return [
            {
                'name': business.name,
                'category': business.category,
                'phone': business.phone,
                'email': business.email,
                'website': business.website,
                'rating': business.rating,
                'reviews': business.reviews,
                'address': business.address,
                'latitude': business.latitude,
                'longitude': business.longitude,
                'google_maps_url': business.google_maps_url,
                'opening_hours': business.opening_hours,
                'photos_count': business.photos_count,
                'owner_claimed': business.owner_claimed,
                'scraped_at': business.scraped_at.isoformat() if business.scraped_at else None
            }
            for business in businesses
        ]
