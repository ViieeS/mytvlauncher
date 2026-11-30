#!/bin/sh
# Development install on a rooted TV with telnet: upload the ipk of the version in package/appinfo.json
# (from `make ipk`) and install it as a developer app. build/ keeps the ipks of older versions too.
# usage: tools/tv/install.sh <tv ip>
set -eu
TV=$1
cd "$(dirname "$0")/../.."
NAME=$(python3 -c 'import json;a=json.load(open("package/appinfo.json"));print("%s_%s_arm.ipk"%(a["id"],a["version"]))')
IPK=build/$NAME
[ -f "$IPK" ] || { echo "install: $IPK not found, run make ipk" >&2; exit 1; }

python3 tools/tv/tvput.py "$TV" "$IPK" "/tmp/$NAME"
python3 tools/tv/tvtelnet.py "$TV" "luna-send -w 120000 -i luna://com.webos.appInstallService/dev/install \
  '{\"id\":\"com.ares.defaultName\",\"ipkUrl\":\"/tmp/$NAME\",\"subscribe\":true}' | grep -m1 -E 'installed|failed|errorText'; \
  rm -f /tmp/$NAME"
