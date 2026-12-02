"""Greetings feature: everything for greetings lives in this folder.

router.py   HTTP endpoints (thin: parse request, call service, shape response)
service.py  business logic, instrumented with @instrument
schemas.py  request/response models
Add repository.py (data access) and models.py (ORM tables) here when the feature needs a database.
"""
