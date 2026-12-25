PYTHON ?= python3
.PHONY: macos macos-source cardputer prepare run check-macos

macos: macos-source
	$(MAKE) -C build/macos

macos-source: prepare
	$(PYTHON) tools/export_macos.py

cardputer: prepare
	cd experiments/cardputer_adv && pio run

prepare:
	$(PYTHON) tools/build_lf.py
	$(PYTHON) tools/build_fm.py
	$(PYTHON) experiments/compact_c/build.py
	$(PYTHON) experiments/cardputer_adv/prepare_instruments.py

run: macos
	./build/macos/muse

check-macos: macos
	./build/macos/muse --check
	$(PYTHON) tools/check_midi.py

.PHONY: ios-source ios
ios-source: prepare
	$(PYTHON) tools/export_ios.py

ios: ios-source
	xcodebuild -project experiments/ios/Muse.xcodeproj -scheme Muse -configuration Debug -destination 'generic/platform=iOS' CODE_SIGNING_ALLOWED=NO build

.PHONY: release
release: export SOURCE_DATE_EPOCH = 1798070400
release:
	$(PYTHON) tools/build_fm.py
	$(PYTHON) tools/build_lf.py
	$(PYTHON) tools/check_c.py
	$(PYTHON) -m unittest discover
	cd experiments/cardputer_adv && pio run -e cardputer-adv
	$(PYTHON) tools/package_cardputer.py
