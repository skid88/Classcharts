# SPDX-FileCopyrightText: 2026 Simon Browne (skid88)
# SPDX-FileCopyrightText: 2019 - 2025 Joakim Sørensen @ludeeus
# SPDX-FileCopyrightText: 2026 Aman Sandhu (aman-sandhu)
# SPDX-License-Identifier: GPL-3.0-only AND MIT
# Original project: https://github.com/skid88/Classcharts
# See LICENSING.md for the scope of GPL and retained MIT portions.

"""DataUpdateCoordinator for the Class Charts integration."""
import logging
import datetime
import requests
import json
import urllib.parse
from datetime import timedelta

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import (
    DOMAIN,
    CONF_PUPIL_ID,
    CONF_DAYS_TO_FETCH,
    HOMEWORK_URL,
    BEHAVIOUR_URL
)

_LOGGER = logging.getLogger(__name__)


class ClassChartsAuthError(Exception):
    """Raised only when Class Charts rejects the stored credentials.

    Kept distinct from UpdateFailed so a genuine bad/changed password triggers
    Home Assistant's re-authentication prompt, while transient problems (server
    outages, timeouts, bad responses) stay as UpdateFailed and simply retry.
    """

# Direct, authenticated V2 endpoints
LOGIN_URL = "https://www.classcharts.com/parent/login"
V2_BASE_URL = "https://www.classcharts.com/apiv2parent"

def sync_get_classcharts_data(email, password, pupil_id, days_to_fetch):
    """Fetch data using the verified V2 Cookie + Auth + Handshake loop."""
    session = requests.Session()

    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/148.0.0.0 Safari/537.36",
        "Accept": "application/json, text/javascript, */*; q=0.01",
        "Accept-Language": "en-US,en;q=0.9",
        "Origin": "https://www.classcharts.com",
        "Referer": "https://www.classcharts.com/",
    })

    try:
        session.headers.update({"Content-Type": "application/x-www-form-urlencoded"})
        login_payload = {
            "_method": "POST",
            "email": email,
            "logintype": "existing",
            "password": password,
            "recaptcha-token": "no-token-available"
        }
        encoded_login = urllib.parse.urlencode(login_payload)

        login_resp = session.post(
            LOGIN_URL,
            data=encoded_login,
            allow_redirects=True,
            timeout=15
        )

        # 2. Extract Authenticated V2 Token from Session Cookies
        cookies_dict = session.cookies.get_dict()
        session_token = None

        raw_cookie_data = cookies_dict.get("parent_session_credentials")
        if raw_cookie_data:
            try:
                decoded_cookie_str = urllib.parse.unquote(raw_cookie_data)
                cookie_json = json.loads(decoded_cookie_str)
                session_token = cookie_json.get("session_id")
            except Exception:
                pass

        # Safe fallback back into the direct cc-session key
        if not session_token:
            session_token = cookies_dict.get("cc-session")

        if not session_token:
            # A successful handshake with no session cookie is Class Charts'
            # "bad credentials" response, so treat it as an auth failure. This
            # lets Home Assistant raise a re-authentication prompt (e.g. after a
            # password change) instead of silently retrying a dead login.
            raise ClassChartsAuthError("Failed to authenticate with Class Charts.")

        # Update core global headers for the modern AJAX interface
        session.headers.update({
            "Authorization": f"Basic {session_token}",
            "X-Requested-With": "XMLHttpRequest",
            "Referer": "https://www.classcharts.com/mobile/parent"
        })
        if "Content-Type" in session.headers:
            del session.headers["Content-Type"]

        # 3. Crucial V2 Ping Handshake Initialization
        ping_resp = session.post(f"{V2_BASE_URL}/ping", data="{}", timeout=10)

        if ping_resp.status_code != 200:
            raise UpdateFailed(f"V2 backend gatekeeper rejected API initialization footprint. Code: {ping_resp.status_code}")

        # Check if ping returns token errors
        try:
            ping_json = ping_resp.json()
            if ping_json.get("success") == 0 or ping_json.get("success") is False:
                raise UpdateFailed(f"V2 API authentication handshake failed: {ping_json.get('error')}")
        except ValueError:
            pass

        # 4. Fetch Updated V2 Timetable Data
        full_schedule = {}
        for i in range(days_to_fetch):
            target_date = datetime.date.today() + datetime.timedelta(days=i)
            date_str = target_date.strftime("%Y-%m-%d")

            resp = session.get(
                f"{V2_BASE_URL}/timetable/{pupil_id}",
                params={"date": date_str},
                timeout=10
            )

            if resp.status_code == 200:
                try:
                    day_data = resp.json()
                    lessons = day_data.get("data", []) if isinstance(day_data, dict) else []
                    full_schedule[date_str] = lessons if isinstance(lessons, list) else []
                except Exception as parse_err:
                    _LOGGER.error("Failed parsing V2 timetable for %s: %s", date_str, parse_err)
            else:
                _LOGGER.error("V2 Timetable query failed for %s. Code: %s", date_str, resp.status_code)

        # 5. Fetch Updated V2 Homework Data
        hw_from = (datetime.date.today() - datetime.timedelta(days=1)).strftime("%Y-%m-%d")
        hw_to = (datetime.date.today() + datetime.timedelta(days=30)).strftime("%Y-%m-%d")

        hw_resp = session.get(
            f"{HOMEWORK_URL}/{pupil_id}",
            params={"display_date": "due_date", "from": hw_from, "to": hw_to},
            timeout=10
        )

        homework_data = {"data": [], "meta": {}}
        if hw_resp.status_code == 200:
            try:
                hw_json = hw_resp.json()
                if isinstance(hw_json, list):
                    homework_data = {"data": hw_json, "meta": {}}
                elif isinstance(hw_json, dict):
                    if "data" in hw_json:
                        homework_data = hw_json
                    else:
                        homework_data = {"data": hw_json.get("homework", hw_json), "meta": hw_json.get("meta", {})}
            except Exception as parse_err:
                _LOGGER.error("Failed parsing V2 homework payload structural map: %s", parse_err)
        else:
            _LOGGER.error("V2 Homework data retrieval failed with code: %s", hw_resp.status_code)

        # Calculate Academic Year Date Boundaries (UK: Sept 1st start)
        now = datetime.date.today()
        acad_start_year = now.year if now.month >= 9 else now.year - 1
        acad_start_date = datetime.date(acad_start_year, 9, 1).strftime("%Y-%m-%d")
        acad_end_date = now.strftime("%Y-%m-%d")

        # 6. Fetch Updated V2 Behaviour Data scoped to the Academic Year
        behaviour_resp = session.get(
            f"https://www.classcharts.com/apiv2parent/behaviour/{pupil_id}",
            params={"from": acad_start_date, "to": acad_end_date},
            timeout=10
        )
        behaviour_data = behaviour_resp.json() if behaviour_resp.status_code == 200 else {}

        # 7. Fetch Updated V2 Activity Data (Detailed Logs) scoped to Academic Year as well
        activity_resp = session.get(
            f"https://www.classcharts.com/apiv2parent/activity/{pupil_id}",
            params={"from": acad_start_date, "to": acad_end_date},
            timeout=10
        )
        activity_data = activity_resp.json() if activity_resp.status_code == 200 else {}

        # Return standardized dictionary for sensors
        return {
            "timetable": full_schedule,
            "homework": homework_data,
            "behaviour_data": behaviour_data,  # This is the summary JSON
            "activity_data": activity_data     # This is the detailed list JSON
        }

    except ClassChartsAuthError:
        # Surface credential failures unchanged so _async_update_data can turn
        # them into a re-authentication prompt rather than a generic retry.
        raise
    except Exception as err:
        _LOGGER.error("Error fetching Class Charts data payload: %s", err)
        raise UpdateFailed(f"Error communicating with V2 API: {err}")
    finally:
        session.close()


class ClassChartsCoordinator(DataUpdateCoordinator):
    """The wrapper class Home Assistant uses to schedule updates."""

    def __init__(self, hass: HomeAssistant, entry):
        """Initialize the coordinator class."""
        self.entry = entry

        self.email = entry.data["email"]
        self.password = entry.data["password"]
        self.pupil_id = entry.data[CONF_PUPIL_ID]

        # Default to 15 minutes if not set in options
        refresh_interval = entry.options.get("refresh_interval", 15)
        self.days_to_fetch = entry.options.get(CONF_DAYS_TO_FETCH, 14)

        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(minutes=refresh_interval),
        )

    async def _async_update_data(self):
        """Route the async coordinator request down to our sync fetch loop."""
        try:
            return await self.hass.async_add_executor_job(
                sync_get_classcharts_data,
                self.email,
                self.password,
                self.pupil_id,
                self.days_to_fetch
            )
        except ClassChartsAuthError:
            # Trigger Home Assistant's re-authentication flow.
            raise ConfigEntryAuthFailed(
                "Class Charts credentials are no longer valid."
            ) from None
