import sys
import os

print("Python Executable:", sys.executable)
print("\nSys Path:")
for p in sys.path:
    print(p)

print("\nAttempting imports:")
try:
    import facebook_scraper
    print("SUCCESS: facebook_scraper imported")
    print("Location:", facebook_scraper.__file__)
except ImportError as e:
    print("FAILURE: facebook_scraper:", e)

try:
    import twikit
    print("SUCCESS: twikit imported")
    print("Location:", twikit.__file__)
except ImportError as e:
    print("FAILURE: twikit:", e)

try:
    import websockets
    print("SUCCESS: websockets imported")
    print("Version:", websockets.version.version)
except ImportError as e:
    print("FAILURE: websockets:", e)
except AttributeError:
    print("SUCCESS: websockets imported (version attribute missing)")
