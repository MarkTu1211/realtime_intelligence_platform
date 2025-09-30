from fastapi import APIRouter
from hkpc_platform.rag.rag_service import router as rag_service_router

def get_rag_router():
    """Get the RAG router instance"""
    return rag_service_router