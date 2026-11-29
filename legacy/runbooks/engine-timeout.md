# Artwork engine timeout

Search phrases: timeout, deadline exceeded, upstream HTTP 504, queue delay, workers busy, shortened deadline.

Use the failed request ID to compare time spent in the queue with time spent processing. If the configured deadline was shortened, compare the active and prior values against actual request timing. If processing never started and all workers were busy, inspect the worker pool and queue depth. A gateway timeout by itself does not establish either cause.
