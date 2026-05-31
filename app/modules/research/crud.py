from sqlalchemy.orm import Session
from typing import Any, Dict, List

from .models import AISearchRequest, AIRawSource, AISearchResult


def create_search_request(db: Session, query: str) -> AISearchRequest:
    """Membuat record awal saat user mengirimkan request."""
    db_request = AISearchRequest(query=query, status="processing")
    db.add(db_request)
    db.commit()
    db.refresh(db_request)
    return db_request


def save_raw_source(db: Session, request_id: int, source_type: str, content: Dict[str, Any]) -> AIRawSource:
    """Menyimpan respon mentah dari Tavily, Booking, atau LLM."""
    db_source = AIRawSource(
        request_id=request_id,
        source_type=source_type,
        content=content
    )
    db.add(db_source)
    db.commit()
    db.refresh(db_source)
    return db_source


def save_search_results(db: Session, request_id: int, results: List[Dict[str, Any]]):
    """Menyimpan list of structured data (hasil ekstraksi JSON) ke database."""
    db_results = []
    for item in results:
        db_result = AISearchResult(
            request_id=request_id,
            hotel_name=item.get("hotel_name"),
            location=item.get("location"),
            price_idr=item.get("price_idr"),
            amenities=item.get("amenities", []),
            source=item.get("source"),
            score=item.get("score"),
            raw_data=item.get("raw_data")
        )
        db_results.append(db_result)
    
    db.add_all(db_results)
    db.commit()


def update_request_metadata(
    db: Session, 
    request_id: int, 
    status: str = "done", 
    metadata: Dict[str, Any] = None
) -> AISearchRequest:
    """Mengupdate status akhir dan tracking metadata LLM."""
    db_request = db.query(AISearchRequest).filter(AISearchRequest.id == request_id).first()
    if db_request:
        db_request.status = status
        if metadata:
            for key, value in metadata.items():
                setattr(db_request, key, value)
        db.commit()
        db.refresh(db_request)
    return db_request