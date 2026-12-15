# V924 R47 physical archive readback on Python 3.14

Use the V923 scope and the same two historical input families in a fresh workspace fixture.
The closest comparison is the V923 reader with None for CreateFile security attributes
and template handle. The V923 V856 marker on disk is a concrete counterexample to that
binding: the wrapper raises before returning a read handle. The corrected reader is
expected to return a handle, verify its File ID and EOF, and reject an equal-byte marker
on a different File ID. Measure completed slot readbacks and correct rejection of the clone.
No historical time, formal R47 acceptance, role start, or protected write is credited.
The first V923 fixture remains in place.
