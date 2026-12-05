# Project Plan and Roadmap

**Project:** Home Assistant TCP Mixer Framework  
**Initial device:** Yamaha DM3 / DM3-D  
**Status:** Foundation scaffold in progress; not yet validated against hardware.

This document is the working plan for turning the initial integration scaffold into
a reliable, reusable Home Assistant framework for TCP command/response devices.
Update the status and checkboxes as work is completed. Do not treat a feature as
complete merely because its code exists: protocol behavior must be verified and
covered by tests.

## Project goals

1. Provide a reusable transport and device-adapter architecture for TCP-controlled
   equipment.
2. Deliver a dependable Yamaha DM3-D integration as the first real implementation.
3. Expose all supported logical mixer channels while allowing the user to select
   which channels and controls create Home Assistant entities.
4. Keep device-specific protocol details out of generic transport, coordinator,
   and entity code.
5. Preserve the existing WyreStorm integration until this framework is proven.
   A WyreStorm adapter can be considered later, without changing or replacing the
   existing repository during initial development.

## Guiding design decisions

- **One shared connection per device.** Entities must not open their own TCP
  sockets. A single transport owns connection lifecycle and command serialization.
- **Adapter boundary.** Device adapters translate logical operations into each
  manufacturer's commands and parse protocol responses.
- **Selected-channel polling.** Only configured channels and properties should be
  queried during normal polling.
- **Notifications where reliable.** Prefer protocol notifications for timely state
  updates when their framing and delivery behavior are understood. Retain periodic
  refresh as a reconciliation/fallback mechanism.
- **Conservative control surface.** Mixer routing and complex configuration remain
  on the physical mixer. Initial Home Assistant controls focus on channel mute/on,
  fader level, and scene recall once verified.
- **Dante is logical I/O.** Do not create separate Dante entities if Dante sources
  and destinations are already represented by the mixer's normal logical channels.
- **Home Assistant configuration.** Start with config flow and Options flow, which
  are the normal config-entry integration pattern. The YAML-shaped selection model
  in the README is a reference schema, not native `configuration.yaml` setup.
  Revisit native YAML only if there is a clear supported use case and a compatible
  Home Assistant architecture.

## Supported DM3 channel inventory

The target inventory is:

| Channel family | Supported selection |
| --- | --- |
| Mono inputs | 1–16, all or selected |
| Stereo input | Enabled / disabled |
| Stereo output | Enabled / disabled |
| Mix outputs | 1–6, all or selected |
| Matrix outputs | 1–2, all or selected |

Mute and fader entities should be independently selectable. Unselected channels
should not create entities or receive routine polling. The exact parameter paths
and index mapping for every family remain subject to hardware validation.

## Roadmap

### Phase 0 — Foundation and project structure

**Status:** Initial scaffold committed on the development branch.

- [x] Create a new repository and keep the existing WyreStorm repository separate.
- [x] Establish separate transport, protocol contract, DM3 adapter, coordinator,
      entity helper, and Home Assistant platform modules.
- [x] Add config-entry setup and an Options flow for channel/control selection.
- [x] Add initial dB conversion helpers and basic unit tests.
- [x] Document known protocol uncertainties.
- [ ] Run formatting, linting, unit tests, and Home Assistant integration checks
      in CI; fix all failures.
- [ ] Review manifest metadata, translations, entity naming, unique IDs, device
      registry information, and current Home Assistant API compatibility.
- [ ] Add tests for config validation, transport behavior, error handling, and
      entity setup/unload.

**Exit criteria:** The repository installs as a custom integration, passes its
automated checks, and has a stable generic adapter/transport boundary. Hardware
control is still disabled or clearly marked experimental until Phase 1.

### Phase 1 — Verify the DM3-D wire protocol

**Status:** Waiting for a capture from the actual mixer.

The current adapter uses community-documented RCP/SCP conventions as a starting
point. Do not assume that a command, response grammar, path, index, or delimiter
is correct for every DM3-D firmware version until confirmed.

Capture and record:

- [ ] Exact DM3-D model and firmware version.
- [ ] Whether the RCP/SCP TCP service is enabled and the actual listening port.
- [ ] Connection greeting and behavior when one client remains connected.
- [ ] Exact command line terminator and response terminator.
- [ ] Whether responses are one line, multi-line, or otherwise framed.
- [ ] Whether asynchronous `NOTIFY` messages arrive between request responses.
- [ ] Representative harmless read-only `get` request and complete response.
- [ ] Representative `get` responses for a mono input, stereo input, Stereo bus,
      Mix bus, and Matrix bus.
- [ ] Confirm zero-based/one-based indexing and both index fields.
- [ ] Confirm exact fader parameter paths and raw values, including the
      negative-infinity sentinel and limits.
- [ ] Confirm the channel `On` parameter path, response, and polarity, and verify
      that it is the correct user-facing mute behavior.
- [ ] Verify write acknowledgements and error responses using safe, reversible
      tests on a non-critical channel.

**Exit criteria:** A protocol reference based on real captures, with fixtures
stored in tests (redacting network identifiers or other private information).
Every implemented path and parser behavior has a corresponding test. No command
is sent to the live mixer based solely on an unverified assumption.

### Phase 2 — Harden the shared TCP transport

**Status:** Initial request/response transport exists; important behaviors remain.

- [ ] Implement a single reader task and explicit message dispatch so unsolicited
      notifications cannot be mistaken for a command response.
- [ ] Define request correlation/serialization behavior based on the observed
      protocol; preserve command ordering if the protocol has no request IDs.
- [ ] Handle greeting/banner data and multi-line responses correctly.
- [ ] Implement connection lifecycle, disconnect detection, bounded reconnect,
      and retry rules. Never blindly retry non-idempotent commands.
- [ ] Ensure pending requests fail cleanly on disconnect and are not left hanging.
- [ ] Add configurable connection and response timeouts.
- [ ] Add structured debug logging with sensitive data minimized.
- [ ] Test fragmentation, coalesced messages, delayed responses, timeouts,
      disconnects, reconnects, and unsolicited notifications with a fake server.
- [ ] Ensure shutdown cancels reader tasks and closes the socket cleanly.

**Exit criteria:** A robust, independently tested transport that supports the
actual DM3-D message framing and can be reused by another TCP device adapter.

### Phase 3 — Complete DM3-D state and controls

- [ ] Implement and test reads for all supported channel families.
- [ ] Parse both fader and on/mute state and expose a consistent internal model.
- [ ] Implement fader writes with validated limits, quantization, and
      negative-infinity handling.
- [ ] Implement mute/on writes only after polarity and semantics are confirmed.
- [ ] Update coordinator state promptly after writes and notifications.
- [ ] Poll only configured entities/properties.
- [ ] Use protocol batching if the device supports it and captures confirm its
      semantics; otherwise keep conservative serialized requests.
- [ ] Add a configurable polling interval and sensible defaults.
- [ ] Avoid unnecessary polling when notifications provide reliable updates.
- [ ] Add tests for every channel family, boundary values, and error cases.

**Exit criteria:** All configured channel entities read and control the intended
physical mixer parameters, with state remaining correct after local mixer changes,
Home Assistant writes, reconnects, and scene changes.

### Phase 4 — Scene recall

Scene support is deliberately deferred until the DM3-D command grammar is
verified. The intended first release is recall-only.

- [ ] Determine how scene names/numbers are enumerated or read.
- [ ] Verify scene recall command syntax and acknowledgement behavior.
- [ ] Handle invalid scene IDs and device-side errors.
- [ ] Expose a Home Assistant select entity only when scene support is enabled.
- [ ] Do not expose scene store, edit, or overwrite operations in the initial scope.

**Exit criteria:** Users can select and recall existing scenes safely; scene
editing and storage remain on the physical mixer.

### Phase 5 — Home Assistant quality and release readiness

- [ ] Verify setup, reconfigure/options changes, reload, and unload behavior.
- [ ] Verify entity availability and recovery after mixer/network outages.
- [ ] Use stable unique IDs and human-readable entity names.
- [ ] Add diagnostics that help troubleshoot connection and protocol problems
      without exposing unnecessary sensitive data.
- [ ] Add README installation, configuration, troubleshooting, and supported
      firmware details.
- [ ] Add CI for tests, linting, formatting, and relevant Home Assistant checks.
- [ ] Test on a real DM3-D for an extended period, including restart and network
      interruption scenarios.
- [ ] Tag a first usable release only after the above checks pass.

**Exit criteria:** A documented, tested, recoverable integration suitable for
normal Home Assistant use.

### Phase 6 — Generalize and add other TCP devices

Only after the DM3-D implementation is stable:

- [ ] Review which transport behaviors are genuinely generic and keep vendor
      protocol parsing in adapters.
- [ ] Define adapter capability metadata so platforms only create controls a
      device actually supports.
- [ ] Add a second device adapter as a design test.
- [ ] Consider a WyreStorm adapter using the existing integration's proven
      protocol behavior, including its required CRLF command terminator.
- [ ] Compare the new adapter against the existing WyreStorm integration before
      considering any migration. Keep the original repository intact until the
      replacement is proven and the user explicitly chooses to migrate.

**Exit criteria:** At least two real adapters use the same tested framework
without leaking vendor-specific assumptions into generic code.

## Immediate next actions

1. Complete the Phase 0 automated checks and resolve any integration/API issues.
2. Obtain a DM3-D connection greeting and a harmless read-only query/response
   capture, along with the mixer firmware version.
3. Use those captures to correct the TCP framing and response parser before
   enabling live control entities.
4. Verify channel addressing and state semantics on each channel family.
5. Then implement notification handling, reconnect behavior, and the remaining
   controls in the order above.

## Hardware validation notes to collect

Keep a short record for each test session:

| Item | Value |
| --- | --- |
| Mixer model | |
| Firmware version | |
| TCP service / port | |
| Capture date | |
| Commands tested | |
| Confirmed response framing | |
| Confirmed channel indexes | |
| Confirmed mute semantics | |
| Open questions | |

## Definition of done

The project is not considered complete until:

- The DM3-D protocol behavior is verified on real hardware.
- All supported channel families can be selectively exposed.
- Mute and fader state and writes are correct and recover after disconnects.
- Scene recall works if enabled, without scene editing/storage.
- Automated tests and Home Assistant checks pass.
- The integration is documented and has been exercised over time on the target
  mixer.
- The generic architecture has been validated by a second adapter before it is
  described as a proven multi-device framework.
