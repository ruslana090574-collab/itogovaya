#!/bin/sh
git add .
git commit -m "$(git log -1 --pretty=%B | grep -oE 'v[0-9]+\.[0-9]+\.[0-9]+' | awk -F. '{print $1 "." $2 "." $3+1}')"
exit 0
