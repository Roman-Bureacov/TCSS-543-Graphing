#!/usr/bin/env bash

for file in ./tests/*
do
  case "$file" in
    *.out);;
    *-large);; # Skip large tests
    *)
      echo running "$file"
      cat "$file" | python3 src/main.py > "$file".out
      case $? in
        0) echo "Passed";;
        *) echo "Failed with" $?;;
      esac
      ;;
  esac
done
