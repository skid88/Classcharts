# SPDX-FileCopyrightText: 2026 Simon Browne (skid88)
# SPDX-License-Identifier: GPL-3.0-only
# Original project: https://github.com/skid88/Classcharts
# See LICENSING.md for the scope of GPL and retained MIT portions.

"""Constants for the Class Charts integration."""

DOMAIN = "classcharts"

# Updated for the standard Class Charts Parent API structure
BASE_URL = "https://www.classcharts.com/apiv2parent"
LOGIN_URL = "https://www.classcharts.com/parent/login"
PING_URL = f"{BASE_URL}/ping"      
PUPILS_URL = f"{BASE_URL}/pupils"
TIMETABLE_URL = f"{BASE_URL}/timetable"
HOMEWORK_URL = f"{BASE_URL}/homeworks"
BEHAVIOUR_URL =  f"{BASE_URL}/activity"

# Configuration Keys
CONF_PUPIL_ID = "pupil_id"

# Attributes
ATTR_TEACHER = "teacher"
ATTR_ROOM = "room"
ATTR_SUBJECT = "subject"

# Options Flow Definitions
CONF_REFRESH_INTERVAL = "refresh_interval"
CONF_DAYS_TO_FETCH = "days_to_fetch"
CONF_SHOW_NO_SCHOOL = "show_no_school"
