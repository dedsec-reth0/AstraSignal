#!/bin/bash
# Shows iOS (IPA) build progress: modules started out of the total and an estimate of the remaining time.
L=${1:-/Users/dedsec/Developer/AstraSignal/.build/ios-build-device.log}
START=$(stat -f %B "$L")
while true; do
  NOW=$(date +%s); EL=$((NOW-START))
  TOTAL=$(grep -m1 -o "Target dependency graph ([0-9]*" "$L" | grep -o "[0-9]*$"); TOTAL=${TOTAL:-50}
  DONE=$(grep -o "(in target '[^']*'" "$L" | sort -u | wc -l | tr -d ' ')
  PCT=$((DONE*100/TOTAL)); [ $PCT -gt 99 ] && PCT=99
  if [ $DONE -gt 0 ]; then LEFT=$((EL*(TOTAL-DONE)/DONE)); else LEFT=0; fi
  clear
  echo "Building AstraSignal for iPhone (App Store Release)"
  echo
  BAR=$(printf '%*s' $((PCT/2)) '' | tr ' ' '#'); printf "[%-50s] %d%%\n" "$BAR" "$PCT"
  echo "Modules started: $DONE of $TOTAL"
  printf "Elapsed: %d min %d s\n" $((EL/60)) $((EL%60))
  printf "Remaining: about %d min (estimate; the last modules take the longest)\n" $((LEFT/60))
  echo; echo "Now: $(grep -o "(in target '[^']*'" "$L" | tail -1 | cut -d"'" -f2)"
  if grep -q "build exit" "$L"; then
    echo; grep -q "build exit 0" "$L" && echo "DONE: build finished successfully. Packaging the IPA." || echo "BUILD ERROR - see the log: $L"
    break
  fi
  sleep 5
done
