# CONTOH PENGGUNAAN DI FASTAPI ENDPOINT ATAU SERVICE
from app.models.engine import get_session
from .crud import create_search_request, save_raw_source, save_search_results, update_request_metadata

def ai_search_pipeline(query: str, db):
    # 1. Catat ke tabel ai_search_requests (Status: processing)
    db_req = create_search_request(db, query)
    
    try:
        # 2. Panggil API Tavily (simpan mentahnya)
        tavily_data = search_tavily(query) 
        save_raw_source(db, db_req.id, "tavily", {"results": tavily_data})
        
        # 3. Lempar ke LLM & dapatkan JSON Output
        llm_output, usage_tokens = panggil_llm(tavily_data)
        
        # 4. Simpan hasil terstruktur ke tabel ai_search_results
        save_search_results(db, db_req.id, llm_output.structured_results)
        
        # 5. Update Metadata AI (Tokens, Model, Cost) & ubah status -> done
        update_request_metadata(db, db_req.id, status="done", metadata={
            "model_name": "gpt-4o-mini",
            "prompt_version": "v1.0",
            "tokens_used": usage_tokens,
            "latency_ms": 1500,
            "cost_estimate": usage_tokens * 0.00000015
        })

    except Exception as e:
        # Jika ada error dari LLM/Tavily, ubah status jadi failed
        update_request_metadata(db, db_req.id, status="failed")
