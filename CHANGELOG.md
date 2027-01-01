# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Fixed

- The rest window follows the main timer, so pausing or resetting works on both.
- Pausing shows the paused state in the window and in the tray icon.
- The rest window is tall enough to show the skip button.
- The timer keeps running while the missing `pynput` warning is open.
- Clicking the tray icon shows or hides the window.
- Settings accept a comma (`0,25`) and refuse zero or negative times.
- A session is saved with the focus time it started with, even if the setting changes on the way.
- The streak no longer drops to zero before the first session of the day.
- The timer counts real elapsed time, so it no longer runs slow. Paused time and time asleep do not count as focus.
- Extension time spent without input is not counted in the break bonus or in the stats.
- Pausing at the exact moment the focus time ends keeps the timer paused.
- The time suggestion uses only the last 10 sessions with the same setting, and needs at least 3 of them.
- An invalid value in the config file resets only that setting. Saving writes through a temporary file, so a power cut does not erase the settings.
- The focus suggestion compares with the current setting and shows the average of the sessions it is based on.
- The weekly chart fits the stats panel, so today's bar is no longer cut off.

### Removed

- The `minimizar_para_tray` setting, which did nothing. Closing the window quits the app.
