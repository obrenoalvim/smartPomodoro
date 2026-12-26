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

### Removed

- The `minimizar_para_tray` setting, which did nothing. Closing the window quits the app.
