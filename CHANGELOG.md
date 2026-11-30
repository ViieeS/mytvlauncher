# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow
[Semantic Versioning](https://semver.org/).

## [Unreleased]

### Changed

- All text in myTV follows the tvOS type scale from Apple's Human Interface Guidelines: Title 1,
  Title 2, Title 3, Headline, Callout, Body, Caption 1 and Caption 2, at their sizes and in Medium,
  or Bold where a title needs emphasis. Each place uses the style for its role: panel and page
  titles, row names, captions, the status clock and the weather. No text is under 23 px. Only the
  big clock faces and the tile monograms stay larger than the scale.
- Text is sharper: white text is no longer thickened, which blurred it once the TV scaled the
  picture up to its 4K panel.
- The Inputs panel is a list: each input shows the TV's own artwork for the device, its name and
  its HDMI port. An input with nothing connected is dimmed and says so. The list follows devices
  plugged in while you were in an app. The input tiles in Settings > Sources use the same artwork.
- Recent Apps shows only what it can open again: apps on the TV and inputs, each input under its
  own name and artwork. The TV's own services, such as LG Home, no longer appear as bare ids.

### Fixed

- In Recent Apps, an app's icon no longer shows as a darker square on its card.

## [1.3.0] - 2026-11-30

### Added

- The home screen follows apps installed or removed elsewhere, such as from the Homebrew Channel
  or LG's own menu: the tiles update on their own, without restarting myTV.

### Fixed

- Uninstalling an app no longer leaves its icon behind in myTV's icon cache. The icons of apps
  removed before this version are cleaned up on the first start.

## [1.2.1] - 2026-11-25

### Fixed

- Updating myTV over a running copy no longer leaves the TV on LG Home. If myTV does not come up
  after the Home screen opens, the watcher launches it again, up to three times, and writes each
  attempt to its log.

## [1.2.0] - 2026-11-25

### Fixed

- After a restart or a power cut while in an app, myTV comes up about 23 s after power-on, after a
  few seconds of the last input. It used to take 30 to 40 s. Left on an input, the TV still comes
  back to that input.
- Power-on after turning the TV off from an app no longer shows the last input for a few seconds
  before myTV. myTV now records where to land the moment the TV starts to turn off.

### Added

- The clock rolls a changed digit: the old one rises away, shrinking and fading, as the new one
  springs up from below. With Reduce motion the two digits cross-fade in place.
- The focused tile carries a soft glint instead of the fixed sheen, as on Apple TV. It follows the
  Magic Remote pointer and slides in from the side focus came from. Holding OK presses the tile
  in, and the tile a menu opens over stays raised under it.

### Changed

- White text is slightly heavier, as macOS draws light text on a dark background, so small labels
  stay readable from the sofa.
- The typeface is Inter instead of Geist, in the UI and the app icon. Inter is the open design
  closest to Apple TV's SF Pro, and its optical sizes follow the text size.
- All digits are the same width, so the clocks no longer shift sideways when a digit changes.
- No text is smaller than 23 px, Apple TV's minimum: tile names, top bar labels, the weather,
  hints and Control Center were 19 to 22 px. A Control Center value too long for its module ends
  with an ellipsis.
- Reduce motion works as on Apple TV: fades stay, nothing slides, zooms or sways, and the dock
  and clock dissolve to their new place instead of jumping. Scrolling a row stays smooth. It used
  to cut every animation, fades included.
- Everything stays inside Apple TV's safe area, 60 px from the top and bottom of the screen. The
  dock sits 23 px higher and the name under a tile is one line, cut with an ellipsis when long.
  The toast and the screensaver hint moved up too.
- The Home button hook is now a key filter in the TV's own key filter chain. It no longer injects
  code into the TV's input daemons, and the package no longer ships ezinject. Most remote buttons
  bound to apps in 1.1.0 must be assigned again.

## [1.1.0] - 2026-11-22

### Added

- Remote app buttons (such as Netflix or Prime Video) can open any installed app: hold OK on a
  tile, choose Assign Remote Button and press the button. Needs the Home button hook on a rooted TV.

### Fixed

- Power-on after leaving the TV in an app opens myTV straight away, with no HDMI shown first, after
  standby and after a full power-off alike. Power-on after leaving it on an input still resumes that
  input. This also holds across the TV's nightly restart in standby.
- myTV no longer stays in its background state when it comes back after power-on.
- Closing an app, for example with Exit app in the browser, returns to myTV instead of LG Home.
- Home opens myTV again after the TV was turned on in the middle of an OLED pixel refresh. The TV
  could list myTV as running with no myTV process, and every launch waited on it.

### Changed

- While another app is in front, myTV frees the wallpapers that are not on screen, about 34 MB.

### Removed

- The Recent row under the home rows. It repeated apps already on screen. Recent apps stay in the
  switcher: hold OK on a tile, then Recent Apps.

## [1.0.0] - 2026-10-30

First public release.

### Added

- Home screen: glass dock, second row and recent apps, focus zoom and lift, running-app dots.
- App management: move, remove from Home and uninstall from the hold-OK menu. Magic Remote hover
  and drag.
- Control Center: sound and picture mode, sleep timer, screen off, backlight, eye comfort.
- Wallpapers: five bundled public-domain paintings, rotation, night dimming, plain colour.
- Screensaver: the TV's own by default, or myTV's photo slideshow with clock or StandBy clock faces.
- Date, time and weather for a chosen city.
- Home button opens myTV on rooted TVs, and the TV returns to myTV after standby.
- Settings for the home screen, wallpaper, screensaver, weather, clock and appearance.

[Unreleased]: https://github.com/ViieeS/mytvlauncher/compare/v1.3.0...HEAD
[1.3.0]: https://github.com/ViieeS/mytvlauncher/releases/tag/v1.3.0
[1.2.1]: https://github.com/ViieeS/mytvlauncher/releases/tag/v1.2.1
[1.2.0]: https://github.com/ViieeS/mytvlauncher/releases/tag/v1.2.0
[1.1.0]: https://github.com/ViieeS/mytvlauncher/releases/tag/v1.1.0
[1.0.0]: https://github.com/ViieeS/mytvlauncher/releases/tag/v1.0.0
