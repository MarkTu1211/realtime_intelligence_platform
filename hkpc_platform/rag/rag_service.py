import json
import os
from fastapi import APIRouter, Query, HTTPException
from typing import List, Dict, Any
from hkpc_platform.core.metrics import api_requests_total, api_request_latency
from .embedder_stub import StubEmbedder

router = APIRouter()

# Global embedder and corpus
embedder = StubEmbedder()
corpus = []
corpus_embeddings = []

def load_corpus():
    """Load Cantonese corpus and compute embeddings"""
    global corpus, corpus_embeddings
    
    corpus_path = "rag/corpus_cantonese_sample.json"
    if not os.path.exists(corpus_path):
        print(f"Warning: Corpus file not found: {corpus_path}")
        return
    
    try:
        with open(corpus_path, 'r', encoding='utf-8') as f:
            corpus = json.load(f)
        
        # Compute embeddings for all documents
        texts = [doc['text'] for doc in corpus]
        corpus_embeddings = embedder.encode(texts)
        
        print(f"Loaded {len(corpus)} documents with embeddings")
        
    except Exception as e:
        print(f"Error loading corpus: {e}")

# Load corpus on module import
load_corpus()

@router.get("/query")
async def rag_query(
    q: str = Query(..., description="Query text in Cantonese/Chinese/English"),
    domain: str = Query(None, description="Filter by domain"),
    top_k: int = Query(3, ge=1, le=10, description="Number of results")
):
    """RAG query endpoint"""
    
    if not corpus:
        raise HTTPException(status_code=500, detail="Corpus not loaded")
    
    try:
        # Encode query
        query_embedding = embedder.encode([q])[0]
        
        # Calculate similarities
        similarities = []
        for i, doc_embedding in enumerate(corpus_embeddings):
            similarity = embedder.similarity(query_embedding, doc_embedding)
            similarities.append((i, similarity))
        
        # Sort by similarity and get top-k
        similarities.sort(key=lambda x: x[1], reverse=True)
        top_results = similarities[:top_k]
        
        # Filter by domain if specified
        results = []
        for doc_idx, similarity in top_results:
            doc = corpus[doc_idx]
            if domain is None or doc.get('domain') == domain:
                results.append({
                    "document": doc,
                    "similarity": round(similarity, 4),
                    "relevance": "high" if similarity > 0.7 else "medium" if similarity > 0.4 else "low"
                })
        
        # Extract intent and urgency (simple rules)
        intent, urgency = extract_intent_urgency(q)
        
        # Generate structured response
        response = {
            "query": q,
            "domain_filter": domain,
            "results": results[:top_k],
            "metadata": {
                "intent": intent,
                "urgency": urgency,
                "language": detect_language(q),
                "total_corpus_size": len(corpus)
            },
            "suggested_actions": generate_suggestions(results, intent)
        }
        # Metrics after successful build
        api_requests_total.labels(method="GET", endpoint="/rag/query", status=200).inc()
        api_request_latency.observe(0.0)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"RAG query error: {str(e)}")

def extract_intent_urgency(query: str) -> tuple:
    """Extract intent and urgency from query (simple rule-based)"""
    query_lower = query.lower()
    
    # Intent detection
    if any(word in query_lower for word in ['異響', '異常', '故障', '問題', '壞', '錯誤']):
        intent = "fault_diagnosis"
    elif any(word in query_lower for word in ['維修', '保養', '清潔', '更換']):
        intent = "maintenance"  
    elif any(word in query_lower for word in ['監控', '檢查', '觀察']):
        intent = "monitoring"
    elif any(word in query_lower for word in ['攻擊', '破解', '異常登入', '安全']):
        intent = "security_incident"
    else:
        intent = "general_inquiry"
    
    # Urgency detection
    if any(word in query_lower for word in ['緊急', '立即', '馬上', '急', '危險', '嚴重']):
        urgency = "high"
    elif any(word in query_lower for word in ['快', '儘快', '重要']):
        urgency = "medium"
    else:
        urgency = "low"
    
    return intent, urgency

def detect_language(text: str) -> str:
    """Simple language detection"""
    chinese_chars = sum(1 for c in text if '\u4e00' <= c <= '\u9fff')
    total_chars = len([c for c in text if c.isalpha()])
    
    if total_chars == 0:
        return "unknown"
    
    chinese_ratio = chinese_chars / total_chars
    if chinese_ratio > 0.5:
        return "cantonese/chinese"
    else:
        return "english"

def generate_suggestions(results: List[Dict], intent: str) -> List[str]:
    """Generate action suggestions based on results and intent"""
    if not results:
        return ["檢查系統狀態", "聯繫技術支援"]
    
    suggestions = []
    
    if intent == "fault_diagnosis":
        suggestions.extend([
            "立即停機檢查",
            "記錄故障時間和狀態", 
            "查看相關傳感器數據"
        ])
    elif intent == "maintenance":
        suggestions.extend([
            "安排維護窗口",
            "準備必要工具和備件",
            "通知相關操作員"
        ])
    elif intent == "security_incident":
        suggestions.extend([
            "啟動安全應急程序",
            "封鎖可疑IP地址",
            "記錄安全事件詳情"
        ])
    else:
        suggestions.extend([
            "參考相關文檔",
            "諮詢專業人員"
        ])
    
    return suggestions[:3]  # Return top 3 suggestions