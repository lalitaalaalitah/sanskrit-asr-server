# Installing VoiceInk from Source (macOS Apple Silicon)

[VoiceInk](https://github.com/Beingpax/VoiceInk) is open-source (GPL-3.0). You can buy the official pre-built app or build it free from source with Xcode.

---

## 1. Prerequisites
- macOS on Apple Silicon (`arm64`)
- Full **Xcode** installed from the App Store (or Apple Developer)
- `cmake` (only needed the first time to build `whisper.xcframework`; with Nix you can run `nix shell nixpkgs#cmake` with no Homebrew required)

Verify your environment:
```sh
sw_vers
uname -m
xcode-select -p
xcodebuild -version
```

---

## 2. Clone & Download Metal Toolchain
```sh
git clone --depth 1 https://github.com/Beingpax/VoiceInk.git ~/Developer/VoiceInk
xcodebuild -downloadComponent MetalToolchain
```
*(The Metal Toolchain is required by `mlx-swift`.)*

---

## 3. Build Locally
With **Nix** (no Homebrew required):
```sh
cd ~/Developer/VoiceInk
nix shell nixpkgs#cmake -c make local
```
Or if `cmake` is already installed on your `PATH`:
```sh
cd ~/Developer/VoiceInk
make local
```
*(Once `~/VoiceInk-Dependencies/whisper.cpp/build-apple/whisper.xcframework` is built, future `make local` runs skip rebuilding `whisper.cpp` and no longer need `cmake`.)*

---

## 4. Install to `/Applications` & Verify
`make local` outputs `~/Downloads/VoiceInk.app`.

```sh
rm -rf /Applications/VoiceInk.app
ditto ~/Downloads/VoiceInk.app /Applications/VoiceInk.app
xattr -cr /Applications/VoiceInk.app
defaults read /Applications/VoiceInk.app/Contents/Info.plist CFBundleShortVersionString
open /Applications/VoiceInk.app
```

Grant **Microphone** and **Accessibility** permissions when prompted.

---

## 5. Updating VoiceInk (On Demand)
Update **on demand** rather than on a background schedule—ad-hoc rebuilds can reset macOS Microphone/Accessibility permissions.

```sh
cd ~/Developer/VoiceInk \
  && git pull --ff-only \
  && make local \
  && rm -rf /Applications/VoiceInk.app \
  && ditto ~/Downloads/VoiceInk.app /Applications/VoiceInk.app \
  && xattr -cr /Applications/VoiceInk.app
```
If upstream updates `whisper.cpp`, prefix `make local` with `nix shell nixpkgs#cmake -c`.

---

## 6. Troubleshooting

| Error | Fix |
| :--- | :--- |
| `Error: cmake is required but not found` | Run `nix shell nixpkgs#cmake -c make local` (or install `cmake`). |
| `cannot execute tool 'metal' due to missing Metal Toolchain` | Run `xcodebuild -downloadComponent MetalToolchain`, then rerun `make local`. |
| Multiple / missing signing identities | Defaults to ad-hoc signing (`-`). Override with `make local LOCAL_CODESIGN_IDENTITY="<SHA or name>"` or force ad-hoc with `LOCAL_CODESIGN_IDENTITY=-`. |
| Mic / Accessibility prompts after rebuild | Expected with ad-hoc signing; re-approve in **System Settings → Privacy & Security**. |

---

## Next Step
After installing VoiceInk, follow **[voiceink-sushrota-setup.md](voiceink-sushrota-setup.md)** to connect the local **Su-śrotā** Sanskrit server (and optional local **Ollama** post-processing).
