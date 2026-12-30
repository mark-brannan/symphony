# signalk-noaa-weather, patched

Patches against [signalk-noaa-weather](https://github.com/sbender9/signalk-noaa-weather) 1.4.4:

- `0001`: with **Notification States** blank, only the alerts covering the
  vessel's position are raised. A list of states works as before.
- `0002`: an alert that NWS has updated stays raised. Stock 1.4.4 skips every
  updated alert.

`build.sh <dir>` applies them, runs `test.js`, and leaves an installable
`signalk-noaa-weather-1.4.4.tgz` in `<dir>`. Nothing in this repo installs it.

With no position, or one NWS refuses, the plugin shows an error and leaves
standing alerts as they were.

The tarball keeps the stock version number, so updating the plugin from the app
store drops the patches.
