import os
import logging

# Configuration logger
logger = logging.getLogger(__name__)

# API Keys Configuration
API_KEYS = {
    "TWELVEDATA_API_KEY": os.environ.get("TWELVEDATA_API_KEY", "b0aeddc0d3514d9ead595dd34c04f544"),
    "FINNHUB_API_KEY": os.environ.get("FINNHUB_API_KEY", "d0dgcv1r01qhd5a0abcgd0dgcv1r01qhd5a0abd0"),
    "FCSAPI_API_KEY": os.environ.get("FCSAPI_API_KEY", "nJ7qQekpYba4tPyaxYXnSXm"),
    "NEWSAPI_API_KEY": os.environ.get("NEWSAPI_API_KEY", "a4acf6f0d33c4de1aa52c4908caf80ba")
}

# API Endpoints
API_ENDPOINTS = {
    "TWELVEDATA": "https://api.twelvedata.com",
    "FINNHUB": "https://finnhub.io/api/v1",
    "FCSAPI": "https://fcsapi.com/api-v3",
    "NEWSAPI": "https://newsapi.org/v2"
}

def get_api_key(provider):
    """
    Get API key for the specified provider
    
    Args:
        provider (str): API provider name
        
    Returns:
        str: API key for the specified provider
    """
    key_name = f"{provider.upper()}_API_KEY"
    
    if key_name in API_KEYS:
        return API_KEYS[key_name]
    else:
        logger.warning(f"API key for {provider} not found")
        return None
        
def get_api_endpoint(provider):
    """
    Get API endpoint for the specified provider
    
    Args:
        provider (str): API provider name
        
    Returns:
        str: API endpoint for the specified provider
    """
    if provider.upper() in API_ENDPOINTS:
        return API_ENDPOINTS[provider.upper()]
    else:
        logger.warning(f"API endpoint for {provider} not found")
        return None

# Fallback option configuration
USE_FALLBACK_PROVIDERS = True

def get_fallback_provider(current_provider):
    """
    Get fallback provider if the current one fails
    
    Args:
        current_provider (str): Current provider that failed
        
    Returns:
        str: Fallback provider name
    """
    # Define fallback hierarchy
    fallback_map = {
        "TWELVEDATA": "FINNHUB",
        "FINNHUB": "FCSAPI",
        "FCSAPI": "TWELVEDATA"
    }
    
    if not USE_FALLBACK_PROVIDERS:
        return None
        
    if current_provider.upper() in fallback_map:
        return fallback_map[current_provider.upper()]
    
    return None