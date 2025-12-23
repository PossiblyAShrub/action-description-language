#!/usr/bin/env ysh

const file = '.tools/antlr-4.13.2-complete.jar'
const url = 'https://www.antlr.org/download/antlr-4.13.2-complete.jar'
const checksum = 'eae2dfa119a64327444672aff63e9ec35a20180dc5b8090b7a6ab85125df4d76'

mkdir -p $(dirname $file)

if ! test -f $file {
  curl -L -o $file $url

  const tmpfile = $(mktemp)
  trap "rm -f $tmpfile" EXIT

  echo "$checksum  $file" > $tmpfile
  if ! sha256sum --check $tmpfile {
    rm -f $file
    echo "Checksum validation failed! Removed unknown file"
    exit 1
  }
} else {
  echo "Already downloaded $file, doing nothing"
}
