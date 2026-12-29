# Studio class cancellation
Replace the pilot logic with these agreed rules. Inputs are valid. The function is pure. Return a Decision(status, credits, release, notify). Credits are whole studio tokens, independent of email. Evaluate R1, R2 and R3 in that order.
R1. An already cancelled booking always returns ("duplicate", 0, False, False).
R2. If the studio cancels, return ("cancelled", 10, True, True), even after class starts and even for muted accounts.
R3. For all other requests, at or after start (minutes <= 0) return ("closed", 0, False, False). Before start always return status "cancelled" and release the place. Notify unless muted.
R4. For a cancellation accepted under R3, refund 10 at least 1440 minutes before start, or at least 360 minutes for a member. For shorter notice refund 4 if a replacement is confirmed and 0 otherwise. Desk and self-service currently have identical refund rules.
R5. Separately, a desk agent must notify for any accepted R3 cancellation with a confirmed replacement, even when muted. No such override in self-service.
