"""Languages endpoint."""

from fastapi import APIRouter
from app.runner.languages import LANGUAGES

router = APIRouter()


@router.get("/languages")
def get_languages():
    """
    Get list of supported languages.
    
    Returns language info, versions, and default limits.
    """
    languages = []
    
    for lang in LANGUAGES.values():
        languages.append({
            "id": lang.id,
            "display_name": lang.display_name,
            "version": lang.version,
            "default_time_limit_ms": lang.default_time_limit_ms,
            "default_memory_limit_mb": lang.default_memory_limit_mb,
        })
    
    return {
        "languages": languages
    }
