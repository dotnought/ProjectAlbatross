<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.svg">
  <img src="assets/logo.svg" alt="Project Albatross. New Horizons. Smoother skies." width="680">
</picture>

# Project Albatross

**New Horizons. Smoother skies.**

A stability, performance, and reliability-focused fork of [Project Dodo](https://github.com/Nycolazs/ProjectDodo), the native recompilation project for *Animal Crossing: New Horizons*. Albatross inherits Dodo's launcher, preparation tools, and runtime. This development pass focuses on save integrity, independent packaging, and automated verification.

You supply the extracted ExeFS and RomFS from your own legally obtained copy. Packages contain the launcher, runtime, preparation tools, and their dependencies. Keep the generated game library, prepared game folder, and personal data private.

- [Install and prepare](#installation)
- [Back up or import an island](#saves)
- [Configure video, controls, and the island clock](#settings)
- [Set up Nextendo or Local Play](#multiplayer)
- [Install mods](#languages-and-mods)
- [Build and contribute](#building-from-source)
- [Verification and open issues](docs/ENGINEERING.md)

## Features

- Native desktop runtime with Vulkan rendering and upstream macOS and Android support.
- Launcher for preparing a game folder, selecting island profiles, and managing mods.
- In-game settings for resolution, aspect ratio, fullscreen, scaling, supported upscalers, and frame generation.
- Keyboard and mouse, supported controllers, and in-game remapping.
- Custom island date and time with normal, accelerated, and frozen clock modes.
- RomFS replacement and NookKit JSON patches, with configurable mod priority.
- Optional Nextendo Online and Local Play. Nextendo sign-in requires a client ID authorized for use with this fork.

## Requirements

These are the inherited platform targets. See the [engineering report](docs/ENGINEERING.md) for the verification status of this branch.

| Platform | Requirements |
| --- | --- |
| Windows x64 | Windows 10 or 11, SSE4.2 or newer CPU, Vulkan 1.3 driver |
| Linux x86-64 | glibc 2.35 or newer, SSE4.2 or newer CPU, Vulkan 1.3 driver |
| macOS | macOS 15 or newer and Apple Silicon |
| Android | Android 10 or newer, ARMv8.2, compatible Vulkan driver. See the [Android guide](docs/ANDROID.md) for device and installation details. |

Use **game update 3.0.3** for new preparations and Nextendo. Upstream supports some older prepared builds, including 3.0.2, 2.0.7, and 1.0.0. Feature support varies by revision. Allow more than 11 GB for the prepared game and extra space for compilation, DLC, and backups. [Version details](docs/VERSIONS.md)

## Installation

### Downloads

Windows builds are attached to successful [GitHub Actions runs](https://github.com/dotnought/ProjectAlbatross/actions/workflows/build.yml). The Windows artifact contains the package and a SHA-256 file. The [release process](docs/RELEASING.md) describes how to verify them. Check [Albatross Releases](https://github.com/dotnought/ProjectAlbatross/releases) for independently published releases.

1. Unpack the entire archive into its own folder. If you also use Dodo, keep each app in a separate installation directory.
2. Open **Start Albatross**. Select **Prepare** and point the launcher at the extracted ExeFS and RomFS for update 3.0.3. For optional Happy Home Paradise content, provide the extracted DLC RomFS separately.
3. Choose a destination. To carry over an existing setup, close both apps, copy the prepared game folder to a separate destination, and choose that copy. Follow the launcher if it prompts you to prepare the native library again.
4. Open **Saves** to verify or import your island before pressing **Play**.

The launcher still recognizes historical `ACNHRecomp` executable and data-folder conventions. Albatross uses its own desktop shortcut identity and its own GitHub update feed. For an existing Android installation, back up before changing apps and consult the [Android guide](docs/ANDROID.md). Android updates require a matching package signature.

## Saves

Close the game and launcher and copy the entire `user/` directory from your prepared game folder to a separate location before upgrading or migrating. Keep a copy of the original prepared folder when space permits. Use only one application with each data root.

| Path | Contents |
| --- | --- |
| `user/device_save/` | The island currently in play |
| `user/profiles/` | Launcher profile copies and the active-profile marker |
| `user/backups/` | In-game manual, import and restore, and automatic backups |
| `user/replaced/` | Retained copies displaced by a launcher import or profile operation |

From the launcher, open **Saves**, select the target profile, then import an extracted save folder such as a JKSV or Checkpoint backup, or a save from another installation or emulator. Confirm the destination before importing. In-game **Save data** also provides backup, import, restore, and export options. Restart the game after an in-game import or restore.

If a switch was interrupted, reopen the launcher and let it reconcile the save and profile markers before playing. If the island looks wrong, close the app before it saves. Make a complete copy of `user/`. To recover a retained island, copy the candidate `device_save` from `user/replaced/` to a separate folder and import it into a new profile. Preserve the active save and recovery directories while checking the result. The structural import checks and interruption tests use synthetic data. Real-save compatibility for this pass remains unverified.

## Settings

Open **Settings** from the launcher or use **F1** in game. On a controller, press **Minus + Plus**.

- **Video** controls the window, fullscreen, aspect ratio, resolution scale, and frame generation where supported. Start with default settings and a 30 FPS cap when diagnosing a graphics or timing problem. Check the [60 FPS notes](docs/NATIVE60.md), [native Metal notes](docs/NATIVE_METAL.md), and [open graphics issues](docs/ENGINEERING.md) before using advanced options.
- **Controls** selects the input device and remaps keyboard and gamepad actions. Configure audio and volume in **Audio**.
- **Game** controls calendar time. Turn off real-time sync to choose a date, change the clock speed, or freeze the island. The frozen moment and accelerated offset are persisted. A moving custom clock uses the host clock as its baseline, so elapsed real time between sessions still advances it.

## Multiplayer

Use game update **3.0.3** and configure a Nextendo OAuth client ID that Nextendo has authorized for your use. Set it in the launcher's **Online** settings, in `config.ini` as `online.nextendo.client_id`, or through `NEXTENDO_CLIENT_ID`. Select **Nextendo Online**, then **Sign in**. Use a Nextendo account in good standing and follow the service's rules. See the [Nextendo guide](docs/NEXTENDO.md) for the setup, supported services, and error diagnostics.

For local multiplayer, use the Local Play option. The [Local Play guide](docs/LOCAL_PLAY.md) covers supported peers and network setup. Reported issue 2219-3004 remains open for investigation.

## Languages and mods

The game uses its upstream language selection. The launcher **Mods** page imports RomFS or NookKit JSON mods, enables or disables them, and controls priority. A higher-priority mod wins when two RomFS mods replace the same path. Install mods that target the version you run and keep a save backup before testing patches that alter progression.

Traditional Switch ExeFS patches are unsupported by the native mod loader. Albatross packages retain Dodo's bundled Brazilian Portuguese translation and SpeedFix parameter files. The launcher prepares the native SpeedFix variant for compatible builds using the upstream preparation path. [SpeedFix notes and license](prepare/recomp/acnh/SPEEDFIX.md) Individual third-party mod packs, hairstyles, clothing, villagers, dialogue mods, and audio mods require compatibility testing.

## Building from source

For Linux standalone development, install a C++20 toolchain, CMake 3.25 or newer, Ninja, Python 3, and zlib development headers. To include the launcher, also install SDL3 development files and put its prefix on `CMAKE_PREFIX_PATH`. The standalone configuration uses synthetic fixtures and runs without game material.

```sh
cmake -S . -B build-tests -G Ninja -DNX_GAME=acnh -DNX_TESTS=ON -DNX_LAUNCHER=OFF -DCMAKE_BUILD_TYPE=Debug
cmake --build build-tests --parallel
ctest --test-dir build-tests --output-on-failure
```

To build just the launcher, set `NX_LAUNCHER=ON` and build the `acnhrecomp_launcher` target. The [preparation tools guide](prepare/README.md) covers local preparation and developer commands. Use the [packaging workflow](.github/workflows/build.yml) for the runtime that loads a separately prepared game library. Platform packaging requirements and verification steps are in [RELEASING.md](docs/RELEASING.md).

When filing an issue, include the Albatross source revision, operating system, CPU and GPU, driver, settings, and steps to reproduce. Remove personal data and tokens from logs. Contributors can run `tools/check_no_game_data.sh` on staged changes. Keep general engineering fixes separate from branding when practical. The [engineering report](docs/ENGINEERING.md) tracks upstream work and open validation. See the [changelog](CHANGELOG.md) for changes on this branch.

## Credits and references

### Contributors

- [Nycolazs](https://github.com/Nycolazs): Project Dodo creator and maintainer, responsible for recompilation, runtime, launcher, and
  releases.
- [erickgodev](https://github.com/erickgodev): controller navigation in the launcher and in-game settings, controller
  vibration, launcher fullscreen, and related UI fixes.
- [SirOMGitsYOU](https://github.com/SirOMGitsYOU): Amiibo / NFC support, Time Travel, Auto-start overhaul, Mod Manager,
  NookKit JSON patch mod support, Multi Save system, Discord Rich Presence integration, Camera App functionality,
  Nextendo + Online support, Ultrawide flicker fix, and FidelityFX / DLSS in the Windows release.
- [vzeol](https://github.com/vzeol): online / local play between computers, Discord Rich Presence, Windows packaging
  fixes, present pacing, and SpeedFix for 3.0.3.
- [YaBoi69er](https://github.com/YaBoi69er): HDR output (scRGB / HDR10) and temporal AA / upscaling — NVIDIA DLSS,
  AMD FSR 3.1–4, and FSR 3 frame generation.
- [Rafacasari](https://github.com/Rafacasari): GitHub Actions release workflow.
- [RonyNjr](https://github.com/RonyNjr): Party Play — up to four controllers on macOS and Linux.
- [cashcon57](https://github.com/cashcon57): recompiler — SADALP / UADALP 64-bit forms clear the destination's upper
  half.
- [Norin](https://www.artstation.com/norinn): the Project Dodo name.

### Project references

- [SuperMarioWonderRecomp](https://github.com/BelmanteGu/SuperMarioWonderRecomp) (MIT): the base framework:
  recompiler, runtime, NVN to Vulkan and shader translation pipeline.
- [Ryujinx / Ryubing](https://codeberg.org/Software_arch/Ryubing) (MIT): the Maxwell shader translator, used
  offline.
- [Dear ImGui](https://github.com/ocornut/imgui) (MIT): the settings screen.
- [MHGURecomp](https://github.com/morerokk/MHGURecomp) by morerokk (MIT): the design of local play between PCs
  (`nn::ldn`, virtual sockets), [docs/LOCAL_PLAY.md](docs/LOCAL_PLAY.md).
- [ldn_mitm](https://github.com/spacemeowx2/ldn_mitm) by spacemeowx2 (GPLv2): the LAN protocol local play speaks, so a
  Switch running it plays with PCs (reimplemented, no code taken), [docs/LOCAL_PLAY.md](docs/LOCAL_PLAY.md).
- [RenoDX](https://github.com/clshortfuse/renodx) by Carlos Lopez Jr. (MIT): the HDR output and tonemapping
  (`SwapChainPass`, `ToneMapPass`, RenoDRT, user grading) compiled into the HDR shaders (`tools/shaders/hdr`; the
  generated `.inc` files are in the repository, regenerating them needs a RenoDX checkout: `tools/gen_spirv_inc.py`).
- [ACNH 60 FPS + SpeedFix](https://github.com/tmouh/acnh-60fps) by tmouh (CC BY-NC 4.0): the 60 FPS game-speed
  rescaling, downloaded by `tools/setup_60fps.sh` (or, with a release, at the first start) and applied on your
  machine. Its patches of main for 3.0.2 and 3.0.3 are in `prepare/recomp/acnh/`, unchanged, under that license
  (`prepare/recomp/acnh/SPEEDFIX.md`).
- [NookKit](https://github.com/acnhmodding/nookkit) by acnhmodding: the JSON patch mod format (Message, Bcsv, Pack)
  that the runtime applies in memory (`runtime/src/nookkit.cpp`, reimplemented in C++).
- [zstd](https://github.com/facebook/zstd) (BSD): decompressing and recompressing the game's `.zs` files for NookKit
  patches.
- [SDL3](https://github.com/libsdl-org/SDL), [Capstone](https://www.capstone-engine.org/),
  [Unicorn](https://www.unicorn-engine.org/), libvpx, libvorbis, AMD FidelityFX FSR 1.
- The menus' look (the launcher and the settings screen, [docs/UI_DESIGN.md](docs/UI_DESIGN.md)):
  [Fredoka](https://github.com/hafontia/Fredoka-One) and [Nunito](https://github.com/googlefonts/nunito) (SIL OFL 1.1)
  for their text, [Lucide](https://lucide.dev) (ISC) for their icons, through
  [IconFontCppHeaders](https://github.com/juliettef/IconFontCppHeaders) by Juliette Foucaut and Doug Binks (zlib).
- Projects studied before starting (summary in [docs/REFERENCES.md](docs/REFERENCES.md)):
  [LASRecomp](https://github.com/peiikai/LASRecomp) (clock, saves, shared fonts, keyboard),
  [SwitchRecomp](https://github.com/bgyss/SwitchRecomp) (HIPC/CMIF/TIPC specifications, validation) and
  [uDPR](https://github.com/shatter9652/uDPR) (resumable staged setup).
- The authors of the Brazilian Portuguese fan translation, which this project supports loading but does not
  distribute.

## License

Project Albatross and Project Dodo use the [MIT License](LICENSE). Code inherited from SuperMarioWonderRecomp keeps its
original copyright notice. Third-party code and data in the repository keep their own licenses: Capstone
(`third_party/capstone/`) is BSD-3-Clause (`LICENSE.TXT`; its LLVM-derived tables: `LICENSE_LLVM.TXT`), and tmouh's
SpeedFix (`prepare/recomp/acnh/speedfix-*.pchtxt`) is CC BY-NC 4.0 (`prepare/recomp/acnh/SPEEDFIX.md`). The
menus' fonts in `assets/fonts/` keep theirs: Fredoka and Nunito are SIL OFL 1.1 (`OFL-Fredoka.txt`,
`OFL-Nunito.txt`), Lucide's icons ISC (`LICENSE-Lucide.txt`); `runtime/src/ui/IconsLucide.h` is zlib
(`runtime/src/ui/IconsLucide-LICENSE.txt`).

This license covers the project's own source code only. It grants no rights to *Animal Crossing: New Horizons*,
which is the property of Nintendo.
