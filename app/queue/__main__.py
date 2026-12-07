"""Worker entry point."""

import sys
from app.queue.worker import JobWorker
from app.core.logging import configure_logging
from app.core.config import settings

if __name__ == "__main__":
    configure_logging(debug=settings.debug)
    
    worker = JobWorker()
    
    try:
        worker.start()
    except KeyboardInterrupt:
        pass
    except Exception as e:
        print(f"Fatal error: {e}", file=sys.stderr)
        sys.exit(1)
