from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, JSON
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

class AISearchRequest(Base):
    __tablename__ = 'ai_search_requests'

    id = Column(Integer, primary_key=True, index=True)
    query = Column(String, nullable=False)
    status = Column(String, default="processing")  # Bisa berisi: processing, done, failed
    created_at = Column(DateTime, default=datetime.utcnow)

    # --- AI Metadata Tracking (Observability & Cost) ---
    model_name = Column(String, nullable=True)      # cth: "gpt-4o-mini"
    prompt_version = Column(String, nullable=True)  # cth: "v1.2-hotel-search"
    latency_ms = Column(Integer, nullable=True)     # cth: 1200 (dalam milidetik)
    tokens_used = Column(Integer, nullable=True)    # cth: 850 (total prompt + completion)
    cost_estimate = Column(Float, nullable=True)    # cth: 0.0015 (estimasi biaya dalam USD)

    results = relationship("AISearchResult", back_populates="request", cascade="all, delete-orphan")
    raw_sources = relationship("AIRawSource", back_populates="request", cascade="all, delete-orphan")


class AISearchResult(Base):
    __tablename__ = 'ai_search_results'

    id = Column(Integer, primary_key=True, index=True)
    request_id = Column(Integer, ForeignKey('ai_search_requests.id', ondelete="CASCADE"), nullable=False)
    
    hotel_name = Column(String, nullable=False)
    location = Column(String)
    price_idr = Column(Integer)  # Harga biasanya lebih presisi disimpan dalam Integer (IDR tidak butuh desimal)
    amenities = Column(JSON)  # Menyimpan List of String: ["WiFi", "Pool"]
    source = Column(String)
    score = Column(Float, nullable=True)
    raw_data = Column(JSON, nullable=True)  # Optional JSONB untuk menyimpan response LLM spesifik
    created_at = Column(DateTime, default=datetime.utcnow)

    request = relationship("AISearchRequest", back_populates="results")


class AIRawSource(Base):
    __tablename__ = 'ai_raw_sources'

    id = Column(Integer, primary_key=True, index=True)
    request_id = Column(Integer, ForeignKey('ai_search_requests.id', ondelete="CASCADE"), nullable=False)
    source_type = Column(String, nullable=False)  # Contoh: tavily, booking, llm
    content = Column(JSON, nullable=False)  # Menyimpan payload mentah dari provider
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relasi ke tabel parent
    request = relationship("AISearchRequest", back_populates="raw_sources")