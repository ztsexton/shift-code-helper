import json
import os
from datetime import datetime, timezone, timedelta
from typing import List, Optional
import logging
from pathlib import Path

from app.models.shift_code import ShiftCode, ShiftCodeCollection

logger = logging.getLogger(__name__)


class StorageService:
    """Service for managing SHIFT code storage in JSON files."""
    
    def __init__(self, file_path: str = "data/shift_codes.json"):
        """
        Initialize the storage service.
        
        Args:
            file_path: Path to the JSON file for storage
        """
        self.file_path = file_path
        # Ensure directory exists
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
    
    def load_codes(self) -> ShiftCodeCollection:
        """
        Load SHIFT codes from the JSON file.
        
        Returns:
            ShiftCodeCollection: Collection of loaded codes
            
        Raises:
            json.JSONDecodeError: If the file contains invalid JSON
        """
        try:
            if not os.path.exists(self.file_path):
                logger.info(f"Storage file {self.file_path} does not exist, returning empty collection")
                return ShiftCodeCollection()
            
            with open(self.file_path, 'r', encoding='utf-8') as file:
                data = json.load(file)
                
            # Convert the data back to ShiftCodeCollection
            collection = ShiftCodeCollection.model_validate(data)
            logger.info(f"Loaded {len(collection.codes)} codes from {self.file_path}")
            return collection
            
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in storage file {self.file_path}: {e}")
            raise
        except Exception as e:
            logger.error(f"Error loading codes from {self.file_path}: {e}")
            raise
    
    def save_codes(self, collection: ShiftCodeCollection) -> None:
        """
        Save SHIFT codes to the JSON file.
        
        Args:
            collection: Collection of codes to save
            
        Raises:
            IOError: If there's an error writing to the file
        """
        try:
            # Update the last_updated timestamp
            collection.last_updated = datetime.now(timezone.utc)
            
            # Convert to dict for JSON serialization
            data = collection.model_dump()
            
            # Create backup of existing file
            self._create_backup()
            
            # Write to file
            with open(self.file_path, 'w', encoding='utf-8') as file:
                json.dump(data, file, indent=2, default=str)
            
            logger.info(f"Saved {len(collection.codes)} codes to {self.file_path}")
            
        except Exception as e:
            logger.error(f"Error saving codes to {self.file_path}: {e}")
            raise
    
    def add_new_codes(self, new_codes: List[ShiftCode]) -> int:
        """
        Add new codes to the existing collection, avoiding duplicates.
        
        Args:
            new_codes: List of new codes to add
            
        Returns:
            int: Number of codes actually added (excluding duplicates)
        """
        try:
            # Load existing codes
            collection = self.load_codes()
            
            # Get existing code strings for duplicate checking
            existing_codes = {code.code for code in collection.codes}
            
            # Filter out duplicates
            codes_to_add = [
                code for code in new_codes 
                if code.code not in existing_codes
            ]
            
            if codes_to_add:
                collection.codes.extend(codes_to_add)
                self.save_codes(collection)
                logger.info(f"Added {len(codes_to_add)} new codes out of {len(new_codes)} provided")
            else:
                logger.info("No new codes to add (all were duplicates)")
            
            return len(codes_to_add)
            
        except Exception as e:
            logger.error(f"Error adding new codes: {e}")
            raise
    
    def get_active_codes(self) -> List[ShiftCode]:
        """
        Get only the currently active codes.
        
        Returns:
            List[ShiftCode]: List of active codes
        """
        collection = self.load_codes()
        return [code for code in collection.codes if code.is_active]
    
    def get_expired_codes(self) -> List[ShiftCode]:
        """
        Get only the expired codes.
        
        Returns:
            List[ShiftCode]: List of expired codes
        """
        collection = self.load_codes()
        return [code for code in collection.codes if code.is_expired]
    
    def get_permanent_codes(self) -> List[ShiftCode]:
        """
        Get only the permanent codes (no expiration).
        
        Returns:
            List[ShiftCode]: List of permanent codes
        """
        collection = self.load_codes()
        return [code for code in collection.codes if code.expiration is None]
    
    def cleanup_expired_codes(self, keep_days: int = 30) -> int:
        """
        Remove expired codes older than specified days.
        
        Args:
            keep_days: Number of days to keep expired codes
            
        Returns:
            int: Number of codes removed
        """
        try:
            collection = self.load_codes()
            initial_count = len(collection.codes)
            
            cutoff_date = datetime.now(timezone.utc) - timedelta(days=keep_days)
            
            # Keep codes that are not expired or were expired recently
            collection.codes = [
                code for code in collection.codes
                if not code.is_expired or (
                    code.expiration and code.expiration >= cutoff_date
                )
            ]
            
            removed_count = initial_count - len(collection.codes)
            
            if removed_count > 0:
                self.save_codes(collection)
                logger.info(f"Cleaned up {removed_count} old expired codes")
            
            return removed_count
            
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")
            raise
    
    def _create_backup(self) -> None:
        """Create a backup of the existing file."""
        try:
            if os.path.exists(self.file_path):
                backup_path = f"{self.file_path}.backup"
                import shutil
                shutil.copy2(self.file_path, backup_path)
                logger.debug(f"Created backup at {backup_path}")
        except Exception as e:
            logger.warning(f"Failed to create backup: {e}")
            # Don't raise - backup failure shouldn't stop the main operation
