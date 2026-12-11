## What was done

Booking endpoint that returns the booked slot.

## Files changed

- app/booking.py
- tests/test_booking.py

## Tests

- tests/test_booking.py::test_book_slot_st_001_ac_1 — covers ST-001/AC-1

## Red evidence

### tests/test_booking.py::test_book_slot_st_001_ac_1

```
E   ModuleNotFoundError: No module named 'app.booking'
```

## Verification

Command: python -m pytest -q
Result: exit 0, 1 passed in 0.02s
Commit: none — not a git repository
