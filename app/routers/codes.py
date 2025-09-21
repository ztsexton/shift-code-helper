from fastapi import APIRouter, HTTPException, Query
from typing import Optional
import logging
from datetime import datetime, timezone

from app.models.shift_code import ShiftCodeResponse, RefreshResponse
from app.services.storage_service import StorageService
from app.services.external_service import ExternalService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/codes", tags=["codes"])

# Initialize services
storage_service = StorageService()
external_service = ExternalService()


@router.get("", response_model=ShiftCodeResponse)
async def get_codes(
    active_only: Optional[bool] = Query(False, description="Return only active codes")
):
    """
    Retrieve all SHIFT codes from storage.
    
    Args:
        active_only: If True, only return currently active codes
        
    Returns:
        ShiftCodeResponse: Response containing codes and statistics
    """
    try:
        logger.info(f"Retrieving codes (active_only={active_only})")
        
        # Load codes from storage
        collection = storage_service.load_codes()
        
        # Filter codes if requested
        codes_to_return = collection.codes
        if active_only:
            codes_to_return = [code for code in collection.codes if code.is_active]
        
        # Calculate statistics
        total_codes = len(collection.codes)
        active_codes = len([code for code in collection.codes if code.is_active])
        expired_codes = len([code for code in collection.codes if code.is_expired])
        permanent_codes = len([code for code in collection.codes if code.expiration is None])
        
        response = ShiftCodeResponse(
            total_codes=total_codes,
            active_codes=active_codes,
            expired_codes=expired_codes,
            permanent_codes=permanent_codes,
            codes=codes_to_return,
            last_updated=collection.last_updated
        )
        
        logger.info(f"Returning {len(codes_to_return)} codes (total: {total_codes})")
        return response
        
    except Exception as e:
        logger.error(f"Error retrieving codes: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Error retrieving codes: {str(e)}"
        )


@router.post("/refresh", response_model=RefreshResponse)
async def refresh_codes():
    """
    Refresh codes by fetching new ones from external sources.
    
    Returns:
        RefreshResponse: Response indicating success and number of new codes added
    """
    try:
        logger.info("Starting code refresh from external sources")
        
        # Get current collection for counting
        current_collection = storage_service.load_codes()
        initial_count = len(current_collection.codes)
        
        # Fetch new codes from external service
        new_codes = await external_service.fetch_new_codes_async()
        logger.info(f"External service returned {len(new_codes)} potential new codes")
        
        # Add new codes to storage (this handles duplicates)
        codes_added = storage_service.add_new_codes(new_codes)
        
        # Get updated count
        updated_collection = storage_service.load_codes()
        final_count = len(updated_collection.codes)
        
        # Create response message
        if codes_added > 0:
            message = f"Successfully added {codes_added} new SHIFT codes"
        else:
            message = "No new codes found or all codes were duplicates"
        
        response = RefreshResponse(
            message=message,
            new_codes_added=codes_added,
            total_codes=final_count,
            timestamp=datetime.now(timezone.utc)
        )
        
        logger.info(f"Refresh completed: {codes_added} new codes added")
        return response
        
    except Exception as e:
        logger.error(f"Error during code refresh: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Error refreshing codes: {str(e)}"
        )
