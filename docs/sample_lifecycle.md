# Sample Lifecycle & Chain of Custody

Every specimen moves through validated backend state transitions, with each step recorded in the immutable `SampleTrackingEvent` log:

1. `collection_requested` → Generated when a test order is confirmed.
2. `collection_assigned` → Assigned to a phlebotomist.
3. `collected` → Phlebotomist records collection timestamp, location, and barcode label.
4. `received` → Specimen arrives at laboratory reception.
5. `accepted` → Verified and accepted for analytical processing.
6. `rejected` / `recollection_required` → Recorded with standardized `SampleRejection` reason (hemolyzed, insufficient volume, clotted, mislabeled, etc.).
7. `processing` → Allocated to a technician and instrument.
8. `completed` → All linked results finalized.
9. `archived` → Post-retention archival.
