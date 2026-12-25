# M5Burner publishing checklist

1. Test the combined binary on a backed-up Cardputer ADV. Check a cold boot
   without USB, landscape display, H and T, volume and bass, G, R and S,
   effects and genre wraparound. Check for audio gaps during key presses.
2. Publish the matching source tag and release files together. Include the
   notices and corresponding framework sources. Verify the public links
   while signed out. Use the real repository URL in the GitHub field.
3. Sign in to M5Burner with your M5Stack community account. Open USER CUSTOM
   and select Publish. Use LISTING.txt, the Cardputer ADV device type and
   cover.jpg. Choose the single combined BIN at offset 0x0. Never use an
   application-only image there or upload a personal flash backup.
4. Keep the initial upload private. Test an install through Share Burn with
   the share code. Confirm version, controls and offline playback, then
   change visibility with Publish when ready.
5. M5Stack recommends the built-in Export tool. If the local client requires
   that format, export only from a freshly erased test device flashed with
   this release. Check the resulting file before uploading.

[Official publishing guide](https://docs.m5stack.com/en/uiflow/m5burner/publish)
