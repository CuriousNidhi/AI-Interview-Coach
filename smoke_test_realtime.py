import time
import traceback

from realtime_engine import start_realtime_analysis, stop_realtime_analysis, get_live_metrics

print('Starting realtime engine smoke test...')
try:
    start_realtime_analysis()
    # run for a short period to collect some metrics
    time.sleep(8)
    metrics = get_live_metrics()
    print('Metrics snapshot:')
    for k, v in metrics.items():
        print(f'  {k}: {v}')
except Exception as e:
    print('Exception during smoke test:')
    traceback.print_exc()
finally:
    stop_realtime_analysis()
    print('Stopped realtime engine.')
