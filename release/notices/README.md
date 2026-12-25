# Firmware dependencies

* M5Cardputer 1.1.1, M5Unified 0.3.1, M5GFX 0.3.1 and IRremote 4.7.1
  use MIT notices. M5Cardputer includes Adafruit TCA8418 code under BSD.
* [Arduino-ESP32 3.3.11](https://github.com/espressif/arduino-esp32/tree/3.3.11)
  includes the Arduino core under LGPL 2.1. Copyright Arduino Team and
  Espressif Systems and contributors. Its source files carry individual
  notices. Use the corresponding sources alongside this release.
* The ESP32-S3 platform uses [ESP-IDF](https://github.com/espressif/esp-idf)
  5.5.5 libraries. The project license is Apache 2.0. Individual components
  can have their own licenses. The exact platform archive is pinned in
  platformio.ini.

To rebuild with a modified Arduino core, extract the matching framework
sources and add a platform_packages override to the cardputer-adv environment
in experiments/cardputer_adv/platformio.ini, pointing to that directory.

    platform_packages =
        framework-arduinoespressif32 @ symlink:///absolute/path/to/framework-arduinoespressif32

Run make prepare, then pio run -d experiments/cardputer_adv -e cardputer-adv.
