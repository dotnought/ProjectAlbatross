# Build and release Project Albatross

Use the GitHub Actions **Build** workflow. Pull requests and pushes to `main` run the standalone Linux tests and Windows x64 packaging job. A manual run also builds Linux x64 and macOS arm64. Android packaging follows the [Android guide](ANDROID.md).

1. Select the source branch in **Actions → Build → Run workflow**. For a release candidate, enter the intended tag, for example `v0.1.0`. A development build can use the default short commit ID.
2. Wait for the Linux and Windows test stages and the packaging job. Download the Windows artifact from the run. It contains `ProjectAlbatross-<version>-windows-x64.zip` and its `.sha256` file. The inner archive opens into the `ProjectAlbatross/` directory.
3. Verify the inner archive with `sha256sum -c ProjectAlbatross-<version>-windows-x64.zip.sha256` in Git Bash. PowerShell users can compare `Get-FileHash -Algorithm SHA256 <archive>` against the digest in the sidecar.
4. Check the source revision inside `README.txt`, test the launcher from the complete archive, and check the redistribution notices. The package has the launcher, player, preparation tools, runtime libraries, and original icons. Game-specific libraries and resources are prepared locally from the player's extracted game. Albatross packages exclude upstream's separately distributed RomFS mod bundles.
5. Before publishing an authorized release, validate a single candidate build against the [verification matrix](ENGINEERING.md). Attach the **inner archive** and checksum. Use the exact version from the workflow so in-app update detection can match the file. Record the source revision and only report verification completed for that build.

The build invokes the inherited packaging scripts for each platform. Windows uses clang-cl, SDL3, Vulkan Headers, vcpkg movie and zlib libraries, and .NET NativeAOT for the shader utility. The workflow declares read-only repository access and pins its actions by commit. Windows packages include the vendor upscaler and frame-generation files and notices. Review the inherited SDK redistributable terms and SpeedFix's CC BY-NC 4.0 scope before changing distribution terms. See [LICENSE](../LICENSE), [THIRD-PARTY notices generator](../tools/release_readme.sh), and [SpeedFix attribution](../prepare/recomp/acnh/SPEEDFIX.md).

To regenerate the Albatross banner and icons from their source, run `python3 tools/make_emblem.py` with Pillow installed. Commit the generated SVG, ICO, ICNS, PNG, and C++ include files together.
