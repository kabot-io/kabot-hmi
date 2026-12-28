# Protocol Reference

## Source of truth

- `backend/state_control_msg.proto`

## Control message used by this HMI

Message: `Control`

Fields currently sent:

- `effort.state.x`
- `effort.state.y`

Transport:

- UDP destination port: `30010`
- UDP destination IP: configurable from UI

## State message consumed by this HMI

Message: `State`

Primary groups currently surfaced in UI:

- `distance_left`, `distance_center`, `distance_right` (metres, capped at 2.0 m)
- `motor_position` (continuous output shaft radians), `motor_velocity` (rad/s)
- `effort`
- `linear_acceleration`
- `angular_velocity`
- `magnetic_field`
- `light_left`, `light_right`
- `current_left`, `bus_voltage_left`, `power_left`
- `current_right`, `bus_voltage_right`, `power_right`
- `current_supply`, `bus_voltage_supply`, `power_supply`

Update firmware and HMI together. In saved scripts, replace `state.distance` with
`state.distance_center` for the previous forward-facing reading, or choose a side.
Each reading has a matching timestamp, e.g. `state.stamps.distance_center` in ms
since boot. Missing readings default to zero with a zero timestamp. Failed samples
leave the last valid reading and timestamp unchanged; check freshness before using
a distance for control. Old firmware does not populate the new fields.

Motor vectors use `.x` for left and `.y` for right, matching `effort`. Position
starts at zero on the first valid encoder pair. The ESP32-S3 targets a new motor
sample and UDP snapshot every 10 ms. Velocity uses the count change over a rolling
40 ms window divided by actual elapsed time. The window is shorter during startup
and after a sampling gap. Both vectors are optional:
check for `None` in Python (`null` over WebSocket) before accessing their axes.
Older firmware has neither vector; the first encoder sample has no velocity.
After a sampling gap longer than three periods, the last velocity is retained
until the next valid interval. Compare `state.stamps.motor_position` and
`state.stamps.motor_velocity` (ms since boot) to detect an older estimate.

Transport:

- UDP bind/listen port: `30011`

## WebSocket messages between UI and backend

From UI to backend:

- `validate` - compile code and return status.
- `run` - set active user code.
- `stop` - clear active user code.
- `control` - send immediate manual effort frame.
- `set_control_target_ip` - update UDP control target IP.

From backend to UI:

- `state` - decoded state payload + stamps.
- `log` - runtime/validation/control status text.
