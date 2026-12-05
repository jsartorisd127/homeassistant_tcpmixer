# Home Assistant TCP Mixer

A reusable Home Assistant foundation for devices controlled over a persistent
TCP command/response connection. The first device adapter targets Yamaha DM3 /
DM3-D using the community-documented RCP/SCP text protocol.

> **Early development / hardware validation required.** The DM3 adapter is a
> scaffold, not a verified production driver. Channel paths, indexes, response
> parsing, mute polarity, and command framing must be validated against the
> actual DM3-D and firmware. See [the validation checklist](docs/PROTOCOL_VALIDATION.md).

## Initial architecture

- One shared TCP transport per mixer, with serialized requests.
- Device-neutral channel model and adapter contract.
- Yamaha DM3 adapter isolated from Home Assistant entities.
- Coordinator polls only configured logical channels.
- Config flow for host/port; Options flow selects channels and controls.
- Fader conversion helpers for Yamaha's documented x100 dB representation.

## Channel inventory

Available selection model: mono inputs 1-16, stereo input, Stereo output,
Mix 1-6, and Matrix 1-2. Mono/Mix/Matrix accept 'all' or a list of channel
numbers. Mute and fader entity creation are independently selectable.

## Install for development

Copy custom_components/tcp_mixer into config/custom_components/tcp_mixer,
restart Home Assistant, then add **TCP Mixer Framework (Yamaha DM3 adapter)**
from Settings → Devices & services. Enter the mixer host and TCP port
(default 49280). Use Configure/Options to select the channels to expose.

## YAML-shaped reference configuration

Home Assistant config entries and the Options flow are the supported setup
mechanism. This is a documentation/reference schema, **not** native
configuration.yaml setup:

```yaml
host: 192.0.2.10
port: 49280
inputs:
  mono: all       # or [1, 2, 3]
  stereo: true
outputs:
  stereo: true
  mix: all        # or [1, 2, 3]
  matrix: all
controls:
  mute: true
  fader: true
polling:
  interval: 10
```

## Current limitations

- TCP transport currently expects one newline-delimited response per request.
- Interleaved NOTIFY events, batching, and robust reconnect/retry are not yet implemented.
- DM3 channel addressing and response grammar are provisional.
- Mute On/off semantics have not been verified on hardware.
- Scene listing/recall is intentionally not exposed yet.
- No Dante-specific entities are modeled; Dante channels should map to the mixer's
  logical I/O once those logical paths are validated.

## Next step

Connect to the DM3-D and share the initial TCP greeting plus one harmless
read-only query/response capture. The transport/parser can then be adapted to
the exact firmware behavior before we enable control entities.
