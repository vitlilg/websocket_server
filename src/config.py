import os

from dotenv import load_dotenv

load_dotenv()


SHUTDOWN_TIMEOUT = int(os.environ.get('SHUTDOWN_TIMEOUT', 1800))
