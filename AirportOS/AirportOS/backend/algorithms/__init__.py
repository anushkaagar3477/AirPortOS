# Expose all scheduling functions for easy import in app.py
from .fcfs import schedule_fcfs
from .sjf import schedule_sjf
from .priority import schedule_priority
from .roundrobin import schedule_rr
from .multilevelqueue import schedule_mq
