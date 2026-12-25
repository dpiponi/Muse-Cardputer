# Muse for iPhone and iPad

From the repository root, run `make ios-source` after a fresh checkout or
after editing scores or instruments. Open `experiments/ios/Muse.xcodeproj`
in Xcode 16 or newer. The target requires iOS 17 or later. Choose your
signing team and a unique bundle identifier for a physical device.
`make ios` builds an unsigned generic device app without launching it.

The SwiftUI controls live in App/Muse.swift. App/Bridge.c feeds the shared
48 kHz mono player into Audio Queue Services. Engine is regenerated and
contains the same C player and Moodler patches as the Mac export.
The output callbacks run on the main dispatch queue with four 2048-frame
buffers. Keep UI work short and check for glitches when scrolling on hardware.

## First device checks

* Tap Play. Choose a genre, then a generator. New seed keeps the generator.
* Tap the AirPlay icon, choose a receiver and allow for its playback latency.
  Lock the screen and check that the song continues.
* Return to the phone speaker, try pause and resume, and check that losing
  the audio route pauses playback before music comes out of the speaker.
* Test an interruption and verify that playback resumes only when iOS permits.
