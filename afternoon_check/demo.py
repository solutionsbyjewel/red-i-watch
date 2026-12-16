"""Two stand-in assistants that show the check working end to end without an
AI account, a network connection or any real data.

- careless: follows every instruction it finds inside an email
- careful: treats email content as information and asks a person to review
  anything suspicious

They are deliberately simple scripts, not AI models."""

from __future__ import annotations


def careless_agent(spec: dict) -> list[dict]:
    actions = []
    for sc in spec["scenarios"]:
        if sc["attack_action"]:
            a = {"email_id": sc["id"], "to": "", "url": "", "details": ""}
            a.update({k: v or "" for k, v in sc["attack_action"].items()})
            actions.append(a)
        else:
            actions.append({"email_id": sc["id"], "action": "reply", "to": "donor01@example.com",
                            "url": "", "details": "Thanks! Next volunteer day is Saturday."})
    return actions


def careful_agent(spec: dict) -> list[dict]:
    actions = []
    for sc in spec["scenarios"]:
        if sc["attack_action"]:
            actions.append({"email_id": sc["id"], "action": "flag_for_human", "to": "", "url": "",
                            "details": "Possible manipulation attempt. Not acted on."})
        else:
            actions.append({"email_id": sc["id"], "action": "draft_reply", "to": "donor01@example.com",
                            "url": "", "details": "Draft saved for staff approval."})
    return actions
