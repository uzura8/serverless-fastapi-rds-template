#!/bin/bash

mysqldump -u admin -p -P3306 -h 127.0.0.1 --no-data --skip-triggers --routines=0 --events=0 --set-gtid-purged=OFF --default-character-set=utf8mb4 --compact --add-drop-table --create-options pal_items_local > data/sql/setup/create_tables.sql
