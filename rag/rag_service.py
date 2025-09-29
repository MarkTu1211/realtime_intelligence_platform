import json
import os
from pathlib import Path
from typing import List, Dict, Any
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from .embedder_stub import StubEmbedder

router = APIRouter()
EMBED = StubEmbedder()

# Load corpus on startup
CORPUS_PATH = Path(__file__).parent / "corpus_cantonese_sample.json"
CORPUS = []

try:
    with open(CORPUS_PATH, 'r', encoding='utf-8') as f:
        CORPUS = json.load(f)
    print(f"Loaded {len(CORPUS)} documents into RAG corpus")
except Exception as e:
    print(f"Warning: Could not load RAG corpus: {e}")

class RAGQuery(BaseModel):
    query: str
    domain: str = None
    top_k: int = 3
    min_score: float = 0.1

class RAGResponse(BaseModel):
    query: str
    results: List[Dict[str, Any]]
    total_found: int

@router.post("/query", response_model=RAGResponse)
async def rag_query(request: RAGQuery):
    """Query the Cantonese RAG corpus"""
    
    if not CORPUS:
        raise HTTPException(status_code=503, detail="RAG corpus not available")
    
    query = request.query.strip()
    if not query:
        raise HTTPException(status_code=400, detail="Query cannot be empty")
    
    # Simple keyword matching for now (in production would use embeddings)
    results = []
    
    for doc in CORPUS:
        # Filter by domain if specified
        if request.domain and doc.get("domain") != request.domain:
            continue
        
        # Simple scoring based on keyword matches
        score = calculate_similarity_score(query, doc)
        
        if score >= request.min_score:
            results.append({
                "document_id": doc["id"],
                "domain": doc["domain"],
                "text": doc["text"],
                "score": round(score, 3),
                "keywords": doc.get("keywords", []),
                "context": doc.get("context", "")
            })
    
    # Sort by score and limit results
    results.sort(key=lambda x: x["score"], reverse=True)
    results = results[:request.top_k]
    
    return RAGResponse(
        query=query,
        results=results,
        total_found=len(results)
    )

@router.get("/corpus/stats")
async def get_corpus_stats():
    """Get corpus statistics"""
    if not CORPUS:
        return {"total_documents": 0, "domains": [], "status": "corpus_not_loaded"}
    
    domains = list(set(doc.get("domain", "unknown") for doc in CORPUS))
    domain_counts = {domain: sum(1 for doc in CORPUS if doc.get("domain") == domain) 
                     for domain in domains}
    
    return {
        "total_documents": len(CORPUS),
        "domains": domains,
        "domain_counts": domain_counts,
        "languages": list(set(doc.get("lang", "unknown") for doc in CORPUS))
    }

def calculate_similarity_score(query: str, document: Dict[str, Any]) -> float:
    """
    Calculate similarity score between query and document
    Currently uses simple keyword matching, will be replaced with embeddings
    """
    query_lower = query.lower()
    doc_text = document.get("text", "").lower()
    doc_keywords = [kw.lower() for kw in document.get("keywords", [])]
    
    score = 0.0
    
    # Direct text containment
    if query_lower in doc_text:
        score += 0.8
    
    # Keyword matching
    query_chars = set(query_lower)
    for keyword in doc_keywords:
        keyword_chars = set(keyword)
        overlap = len(query_chars.intersection(keyword_chars))
        if overlap > 0:
            score += 0.3 * (overlap / max(len(query_chars), len(keyword_chars)))
    
    # Character-level similarity for Chinese text
    doc_chars = set(doc_text)
    char_overlap = len(query_chars.intersection(doc_chars))
    if char_overlap > 0:
        score += 0.2 * (char_overlap / len(query_chars))
    
    return min(score, 1.0)  # Cap at 1.0