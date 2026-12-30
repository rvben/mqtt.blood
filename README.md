# mqtt

Use MQTT 3.1.1 in Blood with caller-managed networking.

## Install

```sh
blood pkg add github:rvben/mqtt.blood@v0.1.1 --name mqtt
```

This workspace uses Blood 0.0.23.

## Usage

The client implements clean sessions, QoS 0 and 1, retained messages, wills,
subscriptions and keepalive. You own the socket, TLS, the clock and the event loop.

Call `tick(now_ms)` to get the next action. On a successful connection call
`connection_opened`. Write `output()` to the transport and pass the actual number
of bytes written to `sent`, including after a partial write. Feed incoming chunks
to `feed` and handle the returned events. On a disconnect call `connection_lost`
and keep ticking for reconnects. Use one monotonic millisecond clock throughout.

The example simulates a broker accepting CONNECT and queues a subscription.
See [the packet tests](mqtt_tests.blood) for publish, retry and acknowledgement
flows. MQTT 5 and QoS 2 are outside this client’s scope.

Run [the example](example/main.blood) with `make example`. Expected output

```text
Connected. SUBSCRIBE ready to send.
```

## Checks

`make check` runs type checking, lint, tests and the example. `make outside`
checks the current commit in a separate project. After a release, `make installed`
installs the tagged dependency in an empty package cache and checks its output.

For fast feedback in the same workspace, use `make test`. When a trusted
runner recreates the checkout at the same absolute path, it can also retain
the compiler database outside the source tree between runs.

```sh
make test-cached TEST_DB="$HOME/.cache/mqtt-tests/0.0.23"
```

Use a separate directory per checkout path, platform and compiler version.
Never import a database from untrusted builds. A different checkout path
needs a fresh database. Use `make check` for full validation. It runs the
tests even when Blood has cached their results.

`make interop` runs a local Mosquitto broker and checks CONNECT, SUBSCRIBE
and a message from a second publisher. It needs Python 3, `mosquitto` and
`mosquitto_pub` on PATH.

## Try another compiler

From the repository root, run the checks and [example](example/main.blood)
with a specific Blood executable. Use an absolute path to the unpacked compiler.

```sh
make compat BLOOD=/path/to/blood
```

The target prints the compiler version, ignores workspace toolchain pins for this
run and reruns the tests without cached verdicts.

## Related Blood libraries

- [onvif.blood](https://github.com/rvben/onvif.blood) Discover cameras, request stream URLs and control pan, tilt and zoom.
- [vision.blood](https://github.com/rvben/vision.blood) Prepare images for detection, measure motion and track objects.
- [rtsp.blood](https://github.com/rvben/rtsp.blood) Negotiate camera streams and parse RTSP, SDP and RTP packets.
- [onnx.blood](https://github.com/rvben/onnx.blood) Run float32 models with an installed copy of ONNX Runtime.
- [rtc.blood](https://github.com/rvben/rtc.blood) Send media over WebRTC with an experimental transport.
- [h264.blood](https://github.com/rvben/h264.blood) Decode progressive H.264 video into YCbCr planes in pure Blood.
- [bitstream.blood](https://github.com/rvben/bitstream.blood) Read H.264 and H.265 picture headers for hardware decoding.

## License

[MIT](LICENSE).
