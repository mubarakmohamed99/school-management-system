from datetime import datetime

def global_context(request):
    return {
        'today': datetime.now(),
    }
