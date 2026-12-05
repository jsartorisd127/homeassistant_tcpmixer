# Yamaha DM3-D protocol validation

**This adapter is not hardware-validated.** The RCP command framing, channel
parameter paths, channel indexes, mute polarity, and response grammar must be
confirmed against the actual DM3-D and firmware before live operation.

Capture and verify:

1. TCP port/listener, greeting, persistent-client behavior.
2. Request and response delimiters; determine how NOTIFY messages interleave.
3. Exact get/set response formats (including OK, OKm, ERROR).
4. Index mapping for mono inputs 1-16, stereo input, Stereo, Mix 1-6, Matrix 1-2.
5. Exact parameter paths for each channel family.
6. Whether the relevant On parameter is the correct mute control and its polarity.
7. Fader boundaries and negative-infinity sentinel.
8. Scene enumeration and recall grammar before adding scene entities.

The current transport serializes one request/response at a time. It does not yet
demultiplex NOTIFY events, batch reads, or implement reconnect/retry policy.
