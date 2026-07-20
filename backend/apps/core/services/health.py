from django.utils.timezone import now


def get_health_status():
    return {
        "status": "healthy",
        "service": "Nexora API",
        "version": "1.0.0",
        "timestamp": now(),
    }