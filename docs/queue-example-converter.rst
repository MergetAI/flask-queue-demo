Testing a URL converter
=======================

Flask uses the converters registered on the application URL map. Register your
converter before adding rules. For example, a converter can normalize a slug to
upper case in its ``to_python`` method. A test request to ``/items/blue`` then
passes ``"BLUE"`` into the endpoint. The matching executable example is in
``tests/test_queue_20.py``.
