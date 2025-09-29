from fastapi import APIRouter
from rag.rag_service import router as rag_service_router

def get_rag_router():
    """Get the RAG router instance"""
    return rag_service_router