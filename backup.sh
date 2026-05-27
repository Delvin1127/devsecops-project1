#!/bin/bash

DATE=$(date +%F)

mysqldump -u root -p studentdb > backup-$DATE.sql