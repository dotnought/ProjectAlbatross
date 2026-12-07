# Changelog

## Unreleased

- Added original Albatross artwork, launcher and desktop branding, and a separate release feed.
- Blocked structurally incomplete imports with empty required save files. Profile operations require the exact listed name and exclude directory symlinks. The player takes an exclusive save lock where supported.
- Kept account API traffic at its configured Nextendo or loopback endpoint. Nextendo sign-in and Discord Rich Presence use operator-configured application IDs.
- Adopted upstream pipeline-cache header validation and atomic replacement. Cache files use the full Vulkan driver cache UUID.
- Added Linux and Windows test stages to the build workflow. Windows artifacts use Albatross names and include an archive checksum and source revision. The archive audit checks that upstream's Brazilian Portuguese and SpeedFix bundles are present and that game dumps and saves are absent.
