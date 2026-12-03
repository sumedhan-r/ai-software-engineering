"""Greetings feature: everything for greetings lives in this folder.

router.py      HTTP endpoints (thin: parse request, call service, shape response)
service.py     business logic, instrumented with @instrument; depends on the repository contract
repository.py  data access: GreetingRepository contract, implementations, and the provider
               that picks one (get_greeting_repository)
schemas.py     request/response models
Add models.py (ORM tables) here when the feature needs a database.
"""
