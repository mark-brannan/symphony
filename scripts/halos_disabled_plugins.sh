# shellcheck shell=bash
# Single source of truth for how the HALOS card's SignalK config is meant to
# differ from the boat's (halos-swap-plan.md). Sourced by halos_preflight.sh
# (to check the difference is exactly this) and halos_config_sync.sh (to
# exclude these files when copying the boat's config onto the card) -- one
# list, so adding or dropping a disabled plugin can't leave the two scripts
# disagreeing.

# Enabled on the boat, disabled on HALOS by decision.
EXPECT="signalk-container signalk-to-influxdb-v2-buffer signalk-notification-player"
# Their plugin-config-data files differ for the same reason -- the disable is
# written into the config -- as does venus.json, which carries the HALOS card's
# own Venus host.
# shellcheck disable=SC2034  # read by the scripts that source this file
CONFIG_EXPECT="${EXPECT// /.json|}.json|venus.json"

# Deprecated npm name still installed on the boat beside its scoped successor.
# Both register one plugin id and SignalK keeps whichever loads first, so the
# card gets only the successor.
# shellcheck disable=SC2034
SUPERSEDED="signalk-to-noforeignland"
# shellcheck disable=SC2034
SUPERSEDED_BY="@noforeignland/signalk-to-noforeignland"

# Build artifacts and machine state in .signalk: never copied to the card,
# whichever script does the copy. package.json is handled by each caller.
# shellcheck disable=SC2034
SIGNALK_STATE_EXCLUDES="node_modules appstore-cache signalk-server skserver-raw_* *.bak* *.deb ssl-*.pem *.sqlite*"
