import os
import json
from peewee import MySQLDatabase, Model, CharField, TextField, JSONField
import requests

# Database connection - will be initialized when functions are called
database = None

class BrainstormingReport(Model):
    """Peewee model for brainstorming_reports table"""
    client_id = CharField(max_length=255, unique=True, primary_key=True)
    brainstorming_report = TextField(default="")
    # Store reports by type as JSON: {report_type: {html_report: "...", raw_report: "..."}}
    report_data = JSONField(default={}, null=True)
    
    class Meta:
        table_name = 'brainstorming_reports'
        database = database

def _get_database():
    """Initialize and return database connection"""
    global database
    if database is None:
        connection_string = os.getenv("MYSQL_DB_CONNECTOR")
        if not connection_string:
            raise ValueError("MYSQL_DB_CONNECTOR environment variable is not set.")
        
        # Parse connection string (format: mysql://user:password@host:port/database)
        # Or handle it based on your connection string format
        # For now, assuming it's a full connection string or we can parse it
        # Peewee needs: MySQLDatabase('database', user='user', password='password', host='host', port=port)
        
        # If connection_string is a full MySQL URI, parse it
        # Otherwise, expect it to be in format that can be parsed
        # For simplicity, assuming format: mysql://user:password@host:port/database
        from urllib.parse import urlparse
        
        parsed = urlparse(connection_string)
        db_name = parsed.path.lstrip('/') or 'sales_reports'
        
        database = MySQLDatabase(
            db_name,
            user=parsed.username or os.getenv("MYSQL_USER", "root"),
            password=parsed.password or os.getenv("MYSQL_PASSWORD", ""),
            host=parsed.hostname or os.getenv("MYSQL_HOST", "localhost"),
            port=parsed.port or int(os.getenv("MYSQL_PORT", "3306"))
        )
        
        # Bind model to database
        BrainstormingReport._meta.database = database
        
        # Create table if it doesn't exist
        database.connect(reuse_if_open=True)
        database.create_tables([BrainstormingReport], safe=True)
    
    return database

def create_blank_project(client_id: str):
    """
    Creates a blank project record if it doesn't already exist.
    """
    db = _get_database()
    
    try:
        # Check if a record with the same client_id exists
        existing_record = BrainstormingReport.get_or_none(BrainstormingReport.client_id == client_id)
        
        if existing_record:
            print(f"Document with client_id '{client_id}' already exists.")
            return True
        
        # If not found, insert the blank record
        BrainstormingReport.create(
            client_id=client_id,
            brainstorming_report="",
            report_data={}
        )
        print(f"New document created for client_id '{client_id}'.")
        return True
    except Exception as e:
        print(f"Error creating blank project: {e}")
        raise

def update_project_report(client_id: str, report_raw: str, report_html: str, report_type: str):
    """
    Updates the report field (report_type) in the project record with the given client_id.
    """
    db = _get_database()
    
    try:
        # Get the existing record
        record = BrainstormingReport.get_or_none(BrainstormingReport.client_id == client_id)
        
        if not record:
            raise ValueError(f"No project found with client_id '{client_id}'")
        
        # Get existing report_data or initialize as empty dict
        report_data = record.report_data if record.report_data else {}
        
        # Build update document for the specific report_type: set whichever fields are provided
        update_doc = {}
        if report_html is not None:
            update_doc["html_report"] = report_html
        if report_raw is not None:
            update_doc["raw_report"] = report_raw
        
        # Update the report_data JSON with the new data under report_type key
        report_data[report_type] = update_doc
        
        # Update the record
        record.report_data = report_data
        record.save()
        
        print(f"Updated project with client_id '{client_id}' for report_type '{report_type}'.")
        
        # Make the HTTP POST request (same as MongoDB version)
        try:
            update_res = requests.post(f"https://stu.globalknowledgetech.com:8444/onboard/update-brainstorming-report/{client_id}/")
        except Exception as e:
            print(f"err status brainstorming report status update: {e}")
        
        return True
        
    except BrainstormingReport.DoesNotExist:
        raise ValueError(f"No project found with client_id '{client_id}'")
    except Exception as e:
        print(f"Error updating project report: {e}")
        raise

