# Local HTTP API of the original lamp

The original firmware can already be controlled in the local network, without a cloud. Useful as a workaround until our electronics exist, and as a stimulus while measuring (set a known brightness, capture the bus).

**Level: DOCUMENTED** by community sources, not checked on our lamp. No official documentation was found. Values may change with a firmware update.

- Discovery: mDNS service `_elg._tcp`
- Base URL: `http://<lamp>:9123/elgato`, no authentication
- `GET /accessory-info`: product name, `hardwareBoardType`, firmware version, serial number
- `GET /lights`, `PUT /lights`: state
- `GET /lights/settings`: exists; fields unknown

```json
{ "numberOfLights": 1, "lights": [ { "on": 1, "brightness": 20, "temperature": 213 } ] }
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
