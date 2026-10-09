#!/usr/bin/env bash
exec taskset -c 8-15,24-31 "$@"
