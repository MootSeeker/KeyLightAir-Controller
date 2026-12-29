# Local HTTP API of the original lamp

The original firmware can already be controlled in the local network, without a cloud. Useful as a workaround until our electronics exist, and as a stimulus while measuring (set a known brightness, capture the bus).

**Level: DOCUMENTED** by community sources, unless marked otherwise. The three GET requests are **MEASURED** on our lamp with firmware 1.0.3 (F-040 to F-044, 2026-12-29), and so is setting the brightness with `PUT /lights` (F-045). Setting `temperature` and `on` is checked as well (F-046 to F-048); mDNS discovery is not. No official documentation was found. Values may change with a firmware update.

- Discovery: mDNS service `_elg._tcp`
- Base URL: `http://<lamp>:9123/elgato`, no authentication
- `GET /accessory-info`: product name, `hardwareBoardType`, firmware version, serial number
- `GET /lights`, `PUT /lights`: state
- `GET /lights/settings`: power-on behaviour and transition times (response of our lamp below)
- Without a configured network the lamp opens its own open access point and answers at `192.168.62.1` (seen on our lamp)

```json
{ "numberOfLights": 1, "lights": [ { "on": 1, "brightness": 20, "temperature": 213 } ] }
```

`GET /lights/settings` on our lamp. The meaning is inferred from the names; what `powerOnBehavior` 1 does and which other values exist is unknown.

```json
{ "powerOnBehavior": 1, "powerOnBrightness": 20, "powerOnTemperature": 213,
  "switchOnDurationMs": 100, "switchOffDurationMs": 300, "colorChangeDurationMs": 100 }
```

| Field | Range | Meaning |
| --- | --- | --- |
| `on` | 0, 1 | off, on |
| `brightness` | 0–100 | percent; the original app uses 3–100. 0 gives darkness without changing `on` |
| `temperature` | 143–344 | mired: 143 ≈ 7000 K, 344 ≈ 2900 K (kelvin = 1 000 000 / mired) |

Partial bodies are accepted. An out-of-range brightness (110) returned 200 and was ignored, so read the state back after writing.

```powershell
curl.exe -X PUT "http://<lamp>:9123/elgato/lights" -d '{\"lights\":[{\"on\":1,\"brightness\":20,\"temperature\":213}]}'
```

The API has no authentication: everyone in the same network can control the lamp. A response of `/accessory-info` contains the serial number, so store it in `private/`.

Sources: <https://apihandyman.io/hacking-elgato-key-light-with-postman/> (full-size Key Light), <https://gist.github.com/sebinside/4812d8979764f4ef8a6c7fb796f285e7> (Key Light and Air), <https://gist.github.com/mjmenger/1069aac25d05eb97686bcda85ac90fc0> (discovery; seen as a search excerpt)
