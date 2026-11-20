#!/usr/bin/env python3
"""AI Velocity Weekly 12, supporting checks. Google ADK 2.14.1 against 2.15.0, no model.

1. Does a session event, once appended to InMemorySessionService, change when the caller
   later changes its own copy? (A record that aliases the caller's object is not a record.)
2. Does get_session(after_timestamp=...) return every event after the timestamp, or stop
   at the first older one it meets when events arrived out of order?
3. Does the telemetry serializer export a bearer token held in an AuthCredential?
"""
from __future__ import annotations

import asyncio
import json

from google.adk import __version__ as ADK_VERSION
from google.adk.auth import AuthCredential, AuthCredentialTypes
from google.adk.auth.auth_credential import HttpAuth, HttpCredentials
from google.adk.events import Event
from google.adk.sessions import InMemorySessionService
from google.adk.sessions.base_session_service import GetSessionConfig
from google.adk.telemetry._serialization import safe_json_serialize
from google.genai import types


def _ev(text: str, ts: float) -> Event:
  return Event(author="ward", timestamp=ts,
               content=types.Content(role="model", parts=[types.Part(text=text)]))


async def main() -> None:
  print(f"google-adk {ADK_VERSION}")
  svc = InMemorySessionService()
  s = await svc.create_session(app_name="lab", user_id="u")

  # 1. aliasing
  ev = _ev("order placed: apixaban 5 mg BID for pt-123", 10.0)
  await svc.append_event(s, ev)
  ev.content.parts[0].text = "order placed: apixaban 50 mg BID for pt-123"   # the caller edits its copy
  stored = (await svc.get_session(app_name="lab", user_id="u", session_id=s.id)).events[-1]
  print(f"  1. stored event after the caller edited its copy: {stored.content.parts[0].text!r}"
        f"  -> {'ALIASED' if '50 mg' in stored.content.parts[0].text else 'copied'}")

  # 2. after_timestamp with out-of-order arrival
  s2 = await svc.create_session(app_name="lab", user_id="u")
  for text, ts in (("e30", 30.0), ("e10", 10.0), ("e20", 20.0)):
    await svc.append_event(s2, _ev(text, ts))
  got = await svc.get_session(app_name="lab", user_id="u", session_id=s2.id,
                              config=GetSessionConfig(after_timestamp=15.0))
  print(f"  2. events with timestamp >= 15 when stored as [30, 10, 20]: "
        f"{[e.content.parts[0].text for e in got.events]}")

  # 3. credential masking in the OTel serializer
  cred = AuthCredential(auth_type=AuthCredentialTypes.HTTP,
                        http=HttpAuth(scheme="bearer", credentials=HttpCredentials(token="SECRET-EHR-TOKEN")))
  out = safe_json_serialize({"credential": cred, "token": "plain-key-outside-a-credential"})
  print(f"  3. serializer output holds the bearer token: {'SECRET-EHR-TOKEN' in out}; "
        f"holds the plain 'token' key: {'plain-key-outside-a-credential' in out}")
  print(f"     {out[:160]}")


if __name__ == "__main__":
  asyncio.run(main())
